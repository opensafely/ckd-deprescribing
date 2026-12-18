##########################################################################
# This script does the following:
# 1. Imports and streamlines the dataset which table 1 will build over
# 2. Defines categorical, continuous and strata variables
# 3. Computes counts (by strata) of the categorical variables (SDC applied)
# 4. Computes median [IQR] (by strata) for the continuous variables
# 5. Combines 3 and 4 into a table 1 and saves output
##########################################################################

# Import libraries and functions -----------------------------------------
message("Import libraries and functions")
library(here)
library(fs)
library(arrow)
library(tidyverse)
library(jsonlite)
source(here::here(
  "analysis",
  "r_functions",
  "utilities",
  "fn_disclosure_control.r"
))
source(here::here(
  "analysis",
  "r_functions",
  "utilities",
  "fn_data_describing.r"
))

# Create output folders --------------------------------------------------
message("Create output folder")
dir_create(here::here("output", "tables"))

# Load the config and the processed covariates for each stage ------------
message("Load the processed baseline covariates")

config <- read_json(
  here::here("output", "ckd_cohort_config.json"),
  simplifyVector = TRUE
)

dataset <- tibble()
for (stage_name in config$ckd_stages_included) {
  dataset <- bind_rows(
    dataset,
    arrow::read_feather(
      here::here(
        "output",
        "data",
        paste0("dataset_basecov_processed_", stage_name, ".arrow")
      )
    )
  )
}

# Process the dataset -------------------------------------
message("Process the dataset")

# Create a CKD stage column
dataset <- dataset |>
  mutate(
    ckd_stage = str_replace(ckd_stage, "^g", "G"), #g4 becomes G4
    basecov_cat_index_year = factor(as.character(year(basecov_date_index)))
  )

# Define the variables of interest for the table
message("Define the variables of interest")

strata_var <- "ckd_stage"

continuous_vars <- c(
  "basecov_num_age",
  "basecov_num_cms"
  # "med_count"
)
categorical_vars <- c(
  # cat=factor, bin=bool
  "basecov_cat_index_year",
  "basecov_cat_sex",
  "basecov_cat_ethnicity",
  "basecov_cat_imd",
  "basecov_cat_region",
  "basecov_bin_care_home",
  "basecov_bin_migrant",
  "basecov_bin_non_english",
  "basecov_bin_homeless",
  "basecov_bin_housebound",
  "basecov_cat_uacr_category",
  "basecov_bin_dm",
  "basecov_bin_cvd_history",
  "basecov_cat_smoker_status",
  "basecov_bin_cms_ckd_only",
  "basecov_bin_cms_dementia",
  "basecov_bin_cms_cancer"
  # "med_cat_polypharmacy"
)

# Calculate SDC_applied denominators
message("Calculate denominators")

totals <- dataset |>
  # total numbers of people in each strata
  count(across(all_of(strata_var)), name = "stratum_N_sdc_applied") |>
  mutate(
    stratum_N_sdc_applied = as.integer(fn_apply_sdc(stratum_N_sdc_applied))
  )

############################################################################
# Deal with the categorical variables first ---------------------------------
############################################################################
message("Categorical variables")

# Keep the factor level order set in fn_ref.r for sorting the final table
category_order <- dataset |>
  select(all_of(categorical_vars)) |>
  map(levels) |> # take all the factors
  unlist(use.names = FALSE) |> # flatten to a single vector
  unique()

# Then change to strings - needed for pivot_longer
dataset <- dataset |>
  mutate(across(all_of(categorical_vars), as.character))

# Pivot long - allows for easy counts across each categorical variable.
# Resulting columns:
# - patient_id
# - strata_var (ckd_stage)
# - characteristic (which is one row per patient per categorical_var)
# - category (the patient's value for the given characteristic)
message("---Pivot long for easy counting")
categorical_vars_long <- dataset |>
  select(patient_id, all_of(strata_var), all_of(categorical_vars)) |>
  pivot_longer(
    cols = -c(patient_id, all_of(strata_var)),
    names_to = "characteristic",
    values_to = "category"
  )

# Count the number of people in each characteristic/category/strata_var group
message("---Count numbers in each category by strata_var")
categorical_vars_counts <- categorical_vars_long |>
  count(
    characteristic,
    category,
    across(all_of(strata_var)),
    name = "N"
  ) |>
  mutate(N_sdc_applied = as.integer(fn_apply_sdc(N)))

# Add in percentages (using SDC principles)
message("---Add in percentages")
categorical_vars_counts <- categorical_vars_counts |>
  left_join(totals, by = strata_var) |>
  mutate(
    percent_sdc_applied = round(100 * N_sdc_applied / stratum_N_sdc_applied, 1)
  ) |>
  filter(category != "FALSE") |> # remove FALSE binary rows
  mutate(category = if_else(category == "TRUE", "Yes", category)) # TRUE --> Yes

# Add a row at the top which is the total numbers overall and in strata
message("---And add rows for totals across strata_var")
categorical_vars_counts <- bind_rows(
  totals |>
    mutate(
      characteristic = "Total",
      category = "All",
      N_sdc_applied = stratum_N_sdc_applied
    ),
  categorical_vars_counts
) |>
  select(-N, -stratum_N_sdc_applied)

# Change to one row per characteristic/category combo
message("---Pivot wide - one row per category")
categorical_vars_wide <- categorical_vars_counts |>
  pivot_wider(
    names_from = all_of(strata_var),
    values_from = c(N_sdc_applied, percent_sdc_applied),
    values_fill = 0 # fill blank values with 0 - non-disclosive
  )


############################################################################
# Now continuous variables -------------------------------------------------
############################################################################
message("Now continuous variables")
continuous_vars_long <- tibble()

# decide number of decimal places to round to for every continuous variable
round_value_lookup <- c(
  basecov_num_age = 0,
  basecov_num_cms = 2
  # add more as becomes necessary - every continuous var needs to be here
)

# Loop over each continuous variable
for (variable in continuous_vars) {
  message(sprintf("---Loop start - %s", variable))

  # set the round_value
  round_value <- round_value_lookup[[variable]]

  # calculate the median_iqr for each strata_var strata
  variable_summary <-
    fn_median_iqr(
      dataset,
      variable,
      "median_iqr",
      strata_var,
      round_value = round_value
    ) |>
    # then add label columns
    mutate(
      characteristic = variable,
      category = "Median (IQR)",
      percent_sdc_applied = NA_character_
    )

  continuous_vars_long <- bind_rows(continuous_vars_long, variable_summary)
  message(sprintf("---Loop end - %s", variable))
}

# have to rename median_iqr to make sure column names match categorical
continuous_vars_long <- continuous_vars_long |>
  rename(N_sdc_applied = median_iqr)

# Change to one row per variable
message("---Pivot wide - one row per continuous variable")
continuous_vars_wide <- continuous_vars_long |>
  pivot_wider(
    names_from = all_of(strata_var),
    values_from = c(N_sdc_applied, percent_sdc_applied)
  )

############################################################################
# Build final table 1 ------------------------------------------------------
############################################################################
message("Build final table 1")

# Coerce the categorical counts to strings so bind_rows works
categorical_vars_wide <- categorical_vars_wide |>
  mutate(across(starts_with("N_sdc_applied"), as.character)) |>
  mutate(across(starts_with("N_sdc_applied"), ~ replace_na(., "[REDACTED]"))) |>
  mutate(
    across(
      starts_with("percent_sdc_applied"),
      ~ if_else(
        characteristic == "Total",
        NA_character_,
        replace_na(as.character(.), "[REDACTED]")
      )
    )
  )


# Row order and display labels for table 1
characteristic_labels <- c(
  "Total" = "Total",
  "basecov_num_age" = "Age, years",
  "basecov_cat_sex" = "Sex",
  "basecov_cat_ethnicity" = "Ethnicity",
  "basecov_cat_imd" = "Index of Multiple Deprivation",
  "basecov_cat_region" = "Region",
  "basecov_cat_index_year" = "Year of index date",
  "basecov_cat_uacr_category" = "Albuminuria category",
  "basecov_bin_dm" = "History of diabetes",
  "basecov_bin_cvd_history" = "History of cardiovascular disease",
  "basecov_num_cms" = "Cambridge Multimorbidity Score",
  "basecov_bin_cms_ckd_only" = "No CMS conditions other than CKD",
  "basecov_bin_cms_dementia" = "History of dementia",
  "basecov_bin_cms_cancer" = "History of cancer within last 5 years",
  "basecov_bin_care_home" = "Care home resident",
  "basecov_bin_migrant" = "Previous code suggested migrant to England",
  "basecov_bin_non_english" = "English not main language",
  "basecov_bin_homeless" = "Code for homelessness within the last year",
  "basecov_bin_housebound" = "Code implying housebound within the last year",
  "basecov_cat_smoker_status" = "Smoking status"
)

table_1 <- bind_rows(categorical_vars_wide, continuous_vars_wide) |>
  arrange(
    factor(characteristic, levels = names(characteristic_labels)), # order above
    category %in% c("Missing", "Not measured"), # put these levels last
    factor(category, levels = category_order)
  ) |>
  mutate(characteristic = characteristic_labels[characteristic])

# Save table 1
message("Save outputs")
write_csv(
  table_1,
  here::here(
    "output",
    "tables",
    "table_1.csv"
  ),
  na = "" # so that blank values in the continuous rows come out blank
)

############################################################################
# Supplementary table - binned counts for histogram of eGFRs at index date -
############################################################################
message("eGFR at index histogram counts")

egfr_index_histogram <- dataset |>
  mutate(egfr_bin = floor(basecov_num_egfr_index)) |> # round down to nearest integer
  count(across(all_of(strata_var)), egfr_bin, name = "N") |>
  mutate(N_sdc_applied = as.integer(fn_apply_sdc(N))) |>
  select(-N) |>
  arrange(across(all_of(strata_var)), desc(egfr_bin)) # top to bottom

write_csv(
  egfr_index_histogram,
  here::here("output", "tables", "egfr_index_histogram.csv"),
  na = "[REDACTED]"
)

############################################################################
# Supplementary table - all CMS components ---------------------------------
############################################################################
message("CMS components table")

cms_components <- dataset |>
  group_by(across(all_of(strata_var))) |>
  summarise(
    across(
      starts_with("basecov_bin_cms_"),
      ~ sum(as.logical(.x))
    )
  ) |>
  pivot_longer(
    -all_of(strata_var),
    names_to = "characteristic",
    values_to = "N"
  ) |>
  left_join(totals, by = strata_var) |> # basically same code as above
  mutate(
    N_sdc_applied = as.integer(fn_apply_sdc(N)),
    percent_sdc_applied = round(100 * N_sdc_applied / stratum_N_sdc_applied, 1)
  ) |>
  select(-N, -stratum_N_sdc_applied) |> # remove none SDC columns
  pivot_wider(
    names_from = all_of(strata_var),
    values_from = c(N_sdc_applied, percent_sdc_applied)
  )

write_csv(
  cms_components,
  here::here("output", "tables", "table_cms_components.csv"),
  na = "[REDACTED]" # all categorical here so can have this in write_csv
)
