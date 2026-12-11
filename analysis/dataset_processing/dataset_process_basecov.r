##########################################################################
# This script does the following for each CKD stage in ckd_stages_included:
# 1. Loads output/dataset_basecov_{ckd_stage}.arrow
# 2. Preprocesses data (type formatting)
# 3. Sets factor reference levels and handles missingness (fn_ref)
# 4. Saves dataset_basecov_processed_{ckd_stage}.arrow
##########################################################################

# Import libraries and functions -----------------------------------------
message("Import libraries and functions")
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
  "fn_ref.r"
))
source(here::here(
  "analysis",
  "r_functions",
  "utilities",
  "fn_data_describing.r"
))

# Create output folders --------------------------------------------------
message("Create output folders")
dir_create(here::here("output", "data"))
dir_create(here::here(
  "output",
  "data_descriptions",
  "process_basecov"
))

# Import config ----------------------------------------------------------
message("Import config")
config <- read_json(
  here::here("output", "ckd_cohort_config.json"),
  simplifyVector = TRUE
)

# Loop through included CKD stages, as in dataset_process_inex_ckd_cohort.r
for (stage_name in config$ckd_stages_included) {
  message(sprintf("\nProcess baseline covariates: %s", stage_name))

  # Load the data
  data_input <- arrow::open_dataset(
    here::here(
      "output",
      paste0("dataset_basecov_", stage_name, ".arrow")
    ),
    format = "ipc"
  )

  # Type format the variables and add the stage
  data_preprocessed <- fn_preprocess(
    arrow_data = data_input,
    one_row_per_patient = TRUE
  ) |>
    collect() |> # fn_ref needs data.frame called into memory
    mutate(ckd_stage = stage_name)

  # uACR only counts if measured in the 2 years up to index (days 0 to 729)
  data_preprocessed <- data_preprocessed |>
    mutate(
      uacr_in_window = coalesce(
        basecov_date_uacr >= basecov_date_index - days(729),
        FALSE
      ),
      # Boolean - T if date is within 2 years of index, F if not
      basecov_num_uacr = if_else(uacr_in_window, basecov_num_uacr, NA),
      basecov_date_uacr = if_else(uacr_in_window, basecov_date_uacr, NA),
      basecov_cat_uacr_category = if_else(
        uacr_in_window,
        basecov_cat_uacr_category,
        "Not measured"
      ),
      basecov_cat_uacr_source = if_else(
        uacr_in_window,
        basecov_cat_uacr_source,
        "Not measured"
      )
    ) |>
    select(-uacr_in_window)

  # skimr() the input for diagnostics (before missingness is recoded)
  fn_describe_data(
    data = data_preprocessed,
    filepath = here::here(
      "output",
      "data_descriptions",
      "process_basecov",
      paste0(stage_name, "_input.txt")
    )
  )

  # fn_ref() handles missingness and sorts factor reference levels
  data_ref <- fn_ref(input = data_preprocessed)

  # T/F for those who only have CKD in their morbidities.
  data_ref <- data_ref |>
    mutate(basecov_bin_cms_ckd_only = basecov_num_cms == 0.213652)

  # skimr() the processed dataset for diagnostics
  fn_describe_data(
    data = data_ref,
    filepath = here::here(
      "output",
      "data_descriptions",
      "process_basecov",
      paste0(stage_name, "_processed.txt")
    )
  )

  # Save dataset
  message(sprintf("Save %s baseline covariates to output/data/", stage_name))
  data_ref |>
    arrow::write_feather(
      here::here(
        "output",
        "data",
        paste0("dataset_basecov_processed_", stage_name, ".arrow")
      )
    )
}
