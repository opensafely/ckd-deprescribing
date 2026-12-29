##########################################################################
# This script does the following
# 1. Loads output/dataset_baseline_meds_counts_{ckd_stage}.arrow files
# 2. Combines them into one dataset with a ckd_stage column
# 3. Pivot_longers the dataset to have one row per patient x ckd stage x
#    bnf chapter x measure x lookback window
# 4. Generates output A (server only, full distribution of med counts) and
#    output B (two p99 files, one per extraction design, for release)
##########################################################################

# Import libraries and functions -----------------------------------------
message("Import libraries and functions \n")
library(fs)
library(here)
library(arrow)
library(tidyverse)
library(jsonlite)
source(here::here(
  "analysis",
  "r_functions",
  "utilities",
  "fn_disclosure_control.r"
))

# Create output folders --------------------------------------------------
message("Create output folders")
dir_create(here::here(
  "output",
  "data_descriptions",
  "process_baseline_meds_counts"
))

# Import config ----------------------------------------------------------
message("Import config")
config <- read_json(
  here::here("output", "ckd_cohort_config.json"),
  simplifyVector = TRUE
)

# Load and bind_rows for each CKD stage ----------------------------------
data_counts <- data.frame()

for (stage_name in config$ckd_stages_included) {
  message(sprintf("Load medication counts: %s", stage_name))

  data_input <- arrow::read_feather(
    here::here(
      "output",
      paste0("dataset_baseline_meds_counts_", stage_name, ".arrow")
    )
  ) |>
    mutate(ckd_stage = stage_name)

  data_counts <- bind_rows(data_counts, data_input)
}

# med_num_all_other_180 is the medication table row count for all dmd codes
# that are not for medicines within BNF chapters 1-4 and 6-10
data_counts <- data_counts |>
  mutate(
    med_num_all_other_180 = med_num_all_any_180 -
      rowSums(across(matches("^med_num_all_\\d+_180$")))
  )

# Reshape to long: one row per patient x chapter x lookback x measure ----
data_counts_long <- data_counts |>
  mutate(across(starts_with("med_num_"), ~ na_if(.x, 0))) |>
  pivot_longer(
    cols = starts_with("med_num_"),
    names_to = c("measure", "bnf_chapter", "lookback"),
    names_pattern = "med_num_(all|distdmd)_(.+)_(\\d+)",
    names_transform = list(lookback = as.integer), # otherwise lookback = str
    values_to = "n_meds",
    values_drop_na = TRUE
  )

### OUTPUT A - full distribution of med counts for viewing on server
# Percentiles among users (>= 1 prescription in chapter and window) -----
counts_all <- data_counts_long |>
  filter(n_meds > 0) |>
  group_by(ckd_stage, bnf_chapter, lookback, measure) |>
  summarise(
    n_users = n(),
    p50 = quantile(n_meds, 0.50, type = 1, names = FALSE),
    p90 = quantile(n_meds, 0.90, type = 1, names = FALSE),
    p95 = quantile(n_meds, 0.95, type = 1, names = FALSE),
    p99 = quantile(n_meds, 0.99, type = 1, names = FALSE),
    p100 = max(n_meds),
    .groups = "drop"
  ) |>
  arrange(ckd_stage, bnf_chapter, lookback, measure)

# Save server-only table (not for release) -------------------------------
message("Save counts_all.csv (server only - not for release)")
write_csv(
  counts_all,
  here::here(
    "output",
    "data_descriptions",
    "process_baseline_meds_counts",
    "counts_all.csv"
  )
)

### OUTPUT B - releasable outputs to guide future medication extraction
# B.1
# p99 of the medication row (all) counts over 180 days for each bnf chapter.
# This is to guide windowed extraction - p99/20 windows for each BNF chapter
counts_p99_all_180 <- data_counts_long |>
  filter(
    # all rows, 180 day lookback, bnf chapters 1-4, 6-10
    measure == "all",
    lookback == 180,
    !bnf_chapter %in% c("any", "other"),
    n_meds > 0
  ) |>
  group_by(ckd_stage, bnf_chapter) |>
  summarise(
    n_users = n(),
    p99 = quantile(n_meds, 0.99, type = 1, names = FALSE),
    n_users_on_or_over_p99 = sum(n_meds >= p99),
    p95 = quantile(n_meds, 0.95, type = 1, names = FALSE),
    n_users_on_or_over_p95 = sum(n_meds >= p95),
    .groups = "drop"
  ) |>
  mutate(
    bnf_chapter = as.integer(bnf_chapter),
    across(starts_with("n_users"), fn_apply_sdc),
    # if n_users_on_or_over_p99 was suppressed, suppress p99
    p99 = replace(p99, is.na(n_users_on_or_over_p99), NA),
    # keep p95 only when p99 is suppressed AND n_users_on_or_over_p95 isn't
    p95 = replace(p95, !is.na(p99) | is.na(n_users_on_or_over_p95), NA),
    # n_users_on_or_over_p95 only shown alongside p95 (i.e. when p99 suppressed)
    n_users_on_or_over_p95 = replace(n_users_on_or_over_p95, !is.na(p99), NA)
  ) |>
  arrange(ckd_stage, bnf_chapter)

# Save release table ------------------------------------------------------
message("Save counts_p99_all_180.csv (for release)")
write_csv(
  counts_p99_all_180,
  here::here(
    "output",
    "data_descriptions",
    "process_baseline_meds_counts",
    "counts_p99_all_180.csv"
  )
)

# B.2
# p99 of distinct dmd code (distdmd) counts over 90 days for each bnf chapter.
# This is to guide extraction of each unique dmd code then bool for chronicity
counts_p99_distdmd_90 <- data_counts_long |>
  filter(
    # distinct dmd codes, 90 day lookback, bnf chapters 1-4, 6-10
    measure == "distdmd",
    lookback == 90,
    !bnf_chapter %in% c("any", "other"),
    n_meds > 0
  ) |>
  group_by(ckd_stage, bnf_chapter) |>
  summarise(
    n_users = n(),
    p99 = quantile(n_meds, 0.99, type = 1, names = FALSE),
    n_users_on_or_over_p99 = sum(n_meds >= p99),
    p95 = quantile(n_meds, 0.95, type = 1, names = FALSE),
    n_users_on_or_over_p95 = sum(n_meds >= p95),
    .groups = "drop"
  ) |>
  mutate(
    bnf_chapter = as.integer(bnf_chapter),
    across(starts_with("n_users"), fn_apply_sdc),
    # if n_users_on_or_over_p99 was suppressed, suppress p99
    p99 = replace(p99, is.na(n_users_on_or_over_p99), NA),
    # keep p95 only when p99 is suppressed AND n_users_on_or_over_p95 isn't
    p95 = replace(p95, !is.na(p99) | is.na(n_users_on_or_over_p95), NA),
    # n_users_on_or_over_p95 only shown alongside p95 (i.e. when p99 suppressed)
    n_users_on_or_over_p95 = replace(n_users_on_or_over_p95, !is.na(p99), NA)
  ) |>
  arrange(ckd_stage, bnf_chapter)

# Save release table ------------------------------------------------------
message("Save counts_p99_distdmd_90.csv (for release)")
write_csv(
  counts_p99_distdmd_90,
  here::here(
    "output",
    "data_descriptions",
    "process_baseline_meds_counts",
    "counts_p99_distdmd_90.csv"
  )
)

# # B.3
# # p99 of distinct bnf substance (distbnf) counts over 90 days for each bnf chapter.
# # This is to guide extraction of each unique bnf substance then bool for chronicity
# counts_p99_distbnf_90 <- data_counts_long |>
#   filter(
#     # distinct bnf substances, 90 day lookback, bnf chapters 1-4, 6-10
#     measure == "distbnf",
#     lookback == 90,
#     !bnf_chapter %in% c("any", "other"),
#     n_meds > 0
#   ) |>
#   group_by(ckd_stage, bnf_chapter) |>
#   summarise(
#     n_users = n(),
#     p99 = quantile(n_meds, 0.99, type = 1, names = FALSE),
#     n_users_on_or_over_p99 = sum(n_meds >= p99),
#     p95 = quantile(n_meds, 0.95, type = 1, names = FALSE),
#     n_users_on_or_over_p95 = sum(n_meds >= p95),
#     .groups = "drop"
#   ) |>
#   mutate(
#     bnf_chapter = as.integer(bnf_chapter),
#     across(starts_with("n_users"), fn_apply_sdc),
#     # if n_users_on_or_over_p99 was suppressed, suppress p99
#     p99 = replace(p99, is.na(n_users_on_or_over_p99), NA),
#     # keep p95 only when p99 is suppressed AND n_users_on_or_over_p95 isn't
#     p95 = replace(p95, !is.na(p99) | is.na(n_users_on_or_over_p95), NA),
#     # n_users_on_or_over_p95 only shown alongside p95 (i.e. when p99 suppressed)
#     n_users_on_or_over_p95 = replace(n_users_on_or_over_p95, !is.na(p99), NA)
#   ) |>
#   arrange(ckd_stage, bnf_chapter)

# # Save release table ------------------------------------------------------
# message("Save counts_p99_distbnf_90.csv (for release)")
# write_csv(
#   counts_p99_distbnf_90,
#   here::here(
#     "output",
#     "data_descriptions",
#     "process_baseline_meds_counts",
#     "counts_p99_distbnf_90.csv"
#   )
# )

# B.4
# p100 of distinct dmd code (distdmd) counts over 90 days, rounded up to the
# nearest 5, for each bnf chapter.
counts_p100_distdmd_90 <- data_counts_long |>
  filter(
    measure == "distdmd",
    lookback == 90,
    !bnf_chapter %in% c("any", "other"),
    n_meds > 0
  ) |>
  group_by(ckd_stage, bnf_chapter) |>
  summarise(
    n_users = n(),
    p100_round5 = ceiling(max(n_meds) / 5) * 5,
    .groups = "drop"
  ) |>
  mutate(bnf_chapter = as.integer(bnf_chapter)) |>
  arrange(ckd_stage, bnf_chapter)

counts_p100_distdmd_90_sdc <- counts_p100_distdmd_90 |>
  mutate(
    n_users = fn_apply_sdc(n_users),
    p100_round5 = replace(p100_round5, is.na(n_users), NA)
  )

# Save release table ------------------------------------------------------
message("Save counts_p100_distdmd_90.csv (for release)")
write_csv(
  counts_p100_distdmd_90_sdc,
  here::here(
    "output",
    "data_descriptions",
    "process_baseline_meds_counts",
    "counts_p100_distdmd_90.csv"
  )
)

# Save slot caps json ------------------------------------------------------
message("Save slot_caps.json")
counts_p100_distdmd_90 |>
  select(-n_users) |>
  complete(
    # make sure that the .json has all the bnf/ckd stage combos
    ckd_stage = config$ckd_stages_included,
    bnf_chapter = c(1:4, 6:10),
    fill = list(p100_round5 = 5) # and fill in the p100_round5 with 5 for anything added
  ) |>
  write_json(
    here::here(
      "output",
      "data_descriptions",
      "process_baseline_meds_counts",
      "slot_caps.json"
    ),
    auto_unbox = TRUE,
    pretty = TRUE
  )
