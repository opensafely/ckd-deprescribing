##########################################################################
# This script does the following:
# 1. Loads the released index year summary from release/
# 2. Works out how many months of each calendar year are in the study window
# 3. Divides each count by those months to give cohort entries per month
# 4. Saves a bar chart with one panel per CKD stage to release/processed/
##########################################################################

###########################################################################
# Setup
##########################################################################

# Import libraries -------------------------------------------------------
library(fs)
library(here)
library(tidyverse)
library(jsonlite)

# Input and output folders -----------------------------------------------
input_directory <- here::here("release", "raw")
# input_test <- here::here(
#   "output",
#   "data_descriptions",
#   "process_inex_ckd_cohort"
# ) # for testing
output_directory <- here::here("release", "processed")
dir_create(output_directory) # not visible publicly

# Import config ----------------------------------------------------------
config <- read_json(
  here::here("output", "ckd_cohort_config.json"),
  simplifyVector = TRUE
)
stages <- config$ckd_stages_included
study_window_start <- config$study_window_start
study_window_end <- config$study_window_end

###########################################################################
# Load data
##########################################################################

index_years <- read_csv(
  # here::here(input_test, "index_year_summary.csv"), # for testing
  here::here(input_directory, "index_year_summary.csv"), # for real data
  col_types = cols(
    index_year = col_integer(),
    n = col_integer(),
    stage = col_character()
  )
)

###########################################################################
# Entries per month
##########################################################################
# Months of each calendar year that fall inside the study window ----------
# e.g. a window of 01/03/2022 to 28/02/2026 gives 10 months for 2022 and
# 2 months for 2026
index_years <- index_years |>
  mutate(
    year_start = pmax(make_date(index_year, 1, 1), study_window_start),
    year_end = pmin(make_date(index_year, 12, 31), study_window_end),
    months_in_window = time_length(
      interval(year_start, year_end + days(1)),
      "month"
    ),
    n_per_month = n / months_in_window
  )

# Stage labels in the order set in the ckd_config --------------------------
index_years <- index_years |>
  mutate(
    stage_label = paste("CKD", str_replace(stage, "^g", "G")),
    stage_label = factor(
      stage_label,
      levels = paste("CKD", str_replace(stages, "^g", "G"))
    )
  )

###########################################################################
# Figure
##########################################################################

message("Draw the index year figure")

index_year_plot <- ggplot(
  index_years,
  aes(x = factor(index_year), y = n_per_month, fill = stage_label)
) +
  geom_col(position = "dodge") +
  scale_y_continuous(expand = expansion(mult = c(0, 0.02))) +
  labs(x = "Index year", y = "Cohort entries per month", fill = NULL) +
  theme_classic(base_size = 6) +
  theme(legend.position = "right")

index_year_plot

# Save -------------------------------------------------------------------
message("Save the index year figure to ", output_directory)
ggsave(
  path(output_directory, "index_year.pdf"),
  index_year_plot,
  width = 120,
  height = 70,
  units = "mm",
  device = cairo_pdf
)
ggsave(
  path(output_directory, "index_year.png"),
  index_year_plot,
  width = 120,
  height = 70,
  units = "mm",
  dpi = 600,
  bg = "white"
)
