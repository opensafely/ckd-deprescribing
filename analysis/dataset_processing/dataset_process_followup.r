##########################################################################
# This script does the following for each CKD stage in ckd_stages_included:
# 1. Loads, processes and skimrs the follow-up dataset
# 2. Derives the follow-up end date and reason for end of follow-up
# 3. Then tabulates two descriptives:
#    - a summary of whether chaining registrations would make a difference
#    - a summary of the follow-up states every 30 days - for subsequent plot
# 4. Then saves processed dataset and outputs
##########################################################################

# Import libraries and functions -----------------------------------------
message("Import libraries and functions \n")
library(fs)
library(here)
library(arrow)
library(tidyverse)
library(jsonlite)
source(here::here("analysis", "r_functions", "utilities", "fn_preprocess.r"))
source(here::here(
  "analysis",
  "r_functions",
  "utilities",
  "fn_data_describing.r"
))
source(here::here(
  "analysis",
  "r_functions",
  "utilities",
  "fn_disclosure_control.r"
))

# Create output folders --------------------------------------------------
message("Create output folders")
dir_create(here::here("output", "data"))
dir_create(here::here(
  "output",
  "data_descriptions",
  "process_followup"
))

# Import config ----------------------------------------------------------
message("Import config")
config <- read_json(
  here::here("output", "ckd_cohort_config.json"),
  simplifyVector = TRUE
)

# Initialise the summary output tables -----------------------------------
registration_followup_summary <- data.frame()
followup_state_summary <- data.frame()

# Big loop through each included CKD stage -----------------------------------
for (stage_name in config$ckd_stages_included) {
  message(sprintf("\nProcess follow-up: %s", stage_name))

  # Load the dataset
  data_input <- arrow::open_dataset(
    here::here(
      "output",
      paste0("dataset_followup_", stage_name, ".arrow")
    ),
    format = "ipc"
  )

  # Type format the variables
  followup_data <- fn_preprocess(
    arrow_data = data_input,
    one_row_per_patient = TRUE
  ) |>
    collect()

  # skimr() the input file for diagnostics
  fn_describe_data(
    data = followup_data,
    filepath = here::here(
      "output",
      "data_descriptions",
      "process_followup",
      paste0(stage_name, "_input.txt")
    )
  )

  # Derive death date, follow-up end date and end reason
  followup_data <- followup_data |>
    mutate(
      fu_date_death = pmin(fu_date_death_gp, fu_date_death_ons, na.rm = TRUE),
      # earliest of patients/ONS sources
      fu_date_max = fu_date_index + days(config$followup_days),
      fu_date_end = pmin(
        fu_date_death,
        fu_date_krt,
        fu_date_reg1_end,
        fu_date_max,
        as.Date(config$followup_window_end), # needed for patients whose follow up < followup_days
        na.rm = TRUE
      ),
      fu_cat_end_reason = case_when(
        # subtly orders these - death taken to be most likely, then krt etc
        fu_date_end == fu_date_death ~ "died",
        fu_date_end == fu_date_krt ~ fu_cat_krt_type,
        fu_date_end == fu_date_reg1_end ~ "deregistered",
        fu_date_end == fu_date_max ~ "2 years",
        .default = "study end"
      )
    )

  # Summarise whether chaining registration periods together would have made a difference
  stage_registration_data <- followup_data |>
    filter(fu_cat_end_reason == "deregistered") |>
    mutate(
      # end date of continuous TPP-registration period
      fu_date_reg_chain_end = case_when(
        is.na(fu_date_reg2_start) ~ fu_date_reg1_end,
        is.na(fu_date_reg3_start) ~ fu_date_reg2_end,
        .default = fu_date_reg3_end
      ),
      fu_date_end_chained = pmin(
        # end date if had allowed chained registrations
        fu_date_death,
        fu_date_krt,
        fu_date_reg_chain_end,
        fu_date_max,
        as.Date(config$followup_window_end),
        na.rm = TRUE
      ),
      fu_num_extra_days = as.numeric(fu_date_end_chained - fu_date_end)
    )

  stage_registration_followup_summary <- stage_registration_data |>
    summarise(
      n_reg1_ends = n(), # number deregistered in follow up period
      n_reg2 = sum(!is.na(fu_date_reg2_start)), # number with a second registration period
      n_reg2_ends = sum(
        # number with a second registration period that ended in follow up period
        !is.na(fu_date_reg2_end) & fu_date_reg2_end < fu_date_max
      ),
      n_reg3 = sum(!is.na(fu_date_reg3_start) & fu_date_reg2_end < fu_date_max), # number with a third registration period
      n_extra_days = sum(fu_num_extra_days > 0), # number of patients who would have had longer follow up
    ) |>
    bind_cols(
      fn_median_iqr(
        data = filter(stage_registration_data, fu_num_extra_days > 0),
        input_var = "fu_num_extra_days",
        output_var = "extra_days_median_iqr",
        round_value = 0
      )
    ) |>
    mutate(
      across(starts_with("n_"), fn_apply_sdc),
      extra_days_median_iqr = if_else(
        is.na(n_extra_days),
        NA,
        extra_days_median_iqr
      ), # redact if n_extra_days redacted
      stage = stage_name
    )

  # Append stages together
  registration_followup_summary <- bind_rows(
    registration_followup_summary,
    stage_registration_followup_summary
  )

  # Tabulate follow-up states every 30 days
  stage_followup_state_summary <- followup_data |>
    filter(
      # remove people who could not have had full follow up - moot with intended windows
      fu_date_index <=
        as.Date(config$followup_window_end) - days(config$followup_days)
    ) |>
    select(fu_date_index, fu_date_end, fu_cat_end_reason) |> # just needed columns
    # create a row for each 30-day follow-up period
    cross_join(tibble(
      day = c(seq(0, config$followup_days, by = 30), config$followup_days)
    )) |>
    mutate(
      state = if_else(
        fu_date_end - fu_date_index <= day & fu_cat_end_reason != "2 years",
        fu_cat_end_reason,
        "under follow-up"
      )
    ) |>
    count(day, state) |>
    mutate(n = fn_apply_sdc(n), stage = stage_name)

  followup_state_summary <- bind_rows(
    followup_state_summary,
    stage_followup_state_summary
  )

  # Save dataset - only columns that are needed
  message(sprintf("Save %s follow-up dataset to output/data/", stage_name))
  followup_data |>
    select(
      patient_id,
      fu_date_index,
      fu_date_end,
      fu_cat_end_reason
    ) |>
    arrow::write_feather(
      here::here(
        "output",
        "data",
        paste0("dataset_followup_processed_", stage_name, ".arrow")
      )
    )
}

# Save outputs

# Registration losses and what chaining registrations would add
message(
  "Save registration summary to output/data_descriptions/process_followup/"
)
write_csv(
  registration_followup_summary,
  here::here(
    "output",
    "data_descriptions",
    "process_followup",
    "registration_followup_summary.csv"
  )
)

# Follow-up states every 30 days, for the follow-up figure
message("Save state summary to output/data_descriptions/process_followup/")
write_csv(
  followup_state_summary,
  here::here(
    "output",
    "data_descriptions",
    "process_followup",
    "followup_state_summary.csv"
  )
)
