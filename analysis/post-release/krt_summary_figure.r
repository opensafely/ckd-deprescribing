##########################################################################
# This script does the following:
# 1. Loads the released secondary_krt_summary.csv from release/
# 2.
##########################################################################

###########################################################################
# Setup
##########################################################################

# Import libraries -------------------------------------------------------
library(fs)
library(here)
library(tidyverse)
library(jsonlite)
library(patchwork)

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

###########################################################################
# Load and manipulate data - primary care KRT data
##########################################################################
# The primary care krt rows from the data_flow.csv files first

primary_krt_summary <- data.frame()

for (stage_name in stages) {
  flow_krt_stage <- read_csv(
    # here::here(input_test, paste0("data_flow_", stage_name, ".csv")), # for testing
    here::here(input_directory, paste0("data_flow_", stage_name, ".csv")), # for real data
    col_types = cols(Description = col_character(), N = col_integer())
  ) |>
    filter(
      str_detect(
        Description,
        "Aged between 18 and 110 on index date|KRT code before index is not"
      )
    ) |>
    mutate(
      stage = stage_name,
      n_excluded_derived = lag(N) - N, # work out the differences
      krt_group = case_when(
        # rename for ease
        str_detect(Description, "Aged between 18 and 110") ~ "pre_krt_filter",
        str_detect(Description, "not dialysis") ~ "primary_dialysis",
        str_detect(Description, "not transplant") ~ "primary_transplant"
      )
    )

  primary_krt_summary <- bind_rows(primary_krt_summary, flow_krt_stage)
}

# Denominator and cohort size for each stage ----------------------------------
primary_krt_totals <- primary_krt_summary |>
  group_by(stage) |>
  summarise(
    n_pre_krt_filter = N[krt_group == "pre_krt_filter"], # total before any krt exc
    n_cohort = N[krt_group == "primary_transplant"], # final cohorts after 1ry krt exc
    primary_dialysis = n_excluded_derived[krt_group == "primary_dialysis"],
    primary_transplant = n_excluded_derived[krt_group == "primary_transplant"]
  )

###########################################################################
# Load secondary care KRT data
##########################################################################

secondary_krt_summary <- read_csv(
  # here::here(input_test, "secondary_krt_summary.csv"), # for testing
  here::here(input_directory, "secondary_krt_summary.csv"), # for real data
  col_types = cols(
    secondary_care_krt_type = col_character(),
    n = col_integer(),
    stage = col_character()
  )
)

###########################################################################
# Combine with primary and create table of totals/pcts
##########################################################################
krt_totals_all <- secondary_krt_summary |>
  filter(secondary_care_krt_type %in% c("dialysis", "transplant")) |>
  pivot_wider(
    names_from = secondary_care_krt_type,
    values_from = n,
    names_prefix = "secondary_" # rename to match the primary krt_groups
  ) |>
  left_join(primary_krt_totals, by = "stage") |>
  mutate(no_krt = n_cohort - secondary_dialysis - secondary_transplant) |>
  pivot_longer(
    c(
      no_krt,
      secondary_transplant,
      secondary_dialysis,
      primary_transplant,
      primary_dialysis
    ),
    names_to = "krt_group",
    values_to = "n"
  ) |>
  group_by(stage) |>
  mutate(
    pct = 100 * n / n_pre_krt_filter, # percentage of all pre-krt filter
    pct_krt = if_else(
      # of those who had a KRT code, percentages
      krt_group == "no_krt",
      NA,
      100 * n / sum(n[krt_group != "no_krt"])
    )
  ) |>
  ungroup()

###########################################################################
# Labels and ordering for the figure
##########################################################################
krt_totals_all <- krt_totals_all |>
  mutate(
    krt_label = factor(
      krt_group,
      levels = c(
        "primary_dialysis",
        "primary_transplant",
        "secondary_dialysis",
        "secondary_transplant",
        "no_krt"
      ),
      labels = c(
        "Dialysis (primary care)",
        "Transplant (primary care)",
        "Dialysis (secondary care only)",
        "Transplant (secondary care only)",
        "No prior KRT code"
      )
    ),
    stage_label = factor(
      stage,
      levels = stages,
      labels = paste("CKD", str_replace(stages, "^g", "G"))
    ),
    segment_label = if_else(
      krt_group == "no_krt",
      "",
      paste0(n, "\n(", round(pct_krt, 1), "%)")
    )
  )

# Finally a tiny table to help constrct geom_segment/geom_text
bracket_data <- krt_totals_all |>
  distinct(stage_label, n_cohort, n_pre_krt_filter) |>
  mutate(cohort_pct = 100 * n_cohort / n_pre_krt_filter)


###########################################################################
# Figures
##########################################################################
krt_colours <- c(
  "Dialysis (primary care)" = "#3b5b7e",
  "Transplant (primary care)" = "#8fa9c4",
  "Dialysis (secondary care only)" = "#9e4f6a",
  "Transplant (secondary care only)" = "#d4a1b3",
  "No prior KRT code" = "#d6d6d6"
)

# FIGURE A - Full bars (0-100%) ---------------------------------------------
full_plot <- ggplot(
  krt_totals_all,
  aes(x = pct, y = stage_label, fill = krt_label)
) +
  geom_col(width = 0.7) + # bars
  geom_segment(
    # the line above the bars to indicate the actual cohort
    data = bracket_data,
    aes(x = 0, xend = cohort_pct, y = stage_label, yend = stage_label),
    inherit.aes = FALSE,
    position = position_nudge(y = 0.4),
    linewidth = 0.5
  ) +
  geom_text(
    # text above the line
    data = bracket_data,
    aes(
      x = cohort_pct / 2,
      y = stage_label,
      label = paste0(
        "Analysed cohort: ",
        n_cohort,
        " (",
        round(cohort_pct, 1),
        "%)"
      )
    ),
    inherit.aes = FALSE,
    position = position_nudge(y = 0.47),
    vjust = 0,
    size = 6 / .pt
  ) +
  scale_fill_manual(values = krt_colours, limits = names(krt_colours)) +
  scale_x_continuous(
    labels = function(x) paste0(x, "%"), # add % to the values on X-axis
    expand = expansion(mult = c(0, 0)) # stop padding at x=0 and x=100
  ) +
  scale_y_discrete(limits = rev) + # puts g4 on top and g5 on bottom
  labs(
    x = "% of patients eligible before KRT exclusion",
    y = NULL,
    fill = "Most recent KRT code before index"
  ) +
  theme_classic(base_size = 6)

# FIGURE B - KRT patients only (0-100% of those with a KRT code) ------------
krt_only_plot <- ggplot(
  filter(krt_totals_all, krt_group != "no_krt"),
  aes(x = pct_krt, y = stage_label, fill = krt_label)
) +
  geom_col(width = 0.7, show.legend = TRUE) +
  geom_text(
    aes(label = segment_label),
    position = position_stack(vjust = 0.5),
    size = 6 / .pt,
    lineheight = 0.9
  ) +
  scale_fill_manual(values = krt_colours, limits = names(krt_colours)) +
  scale_x_continuous(
    labels = function(x) paste0(x, "%"),
    expand = expansion(mult = c(0, 0))
  ) +
  scale_y_discrete(limits = rev) +
  labs(
    x = "% of patients with a KRT code",
    y = NULL,
    fill = "Most recent KRT code before index"
  ) +
  theme_classic(base_size = 6)

# Combine panels A and B -----------------------------------------------------
krt_plot <- full_plot /
  krt_only_plot + # panel A on top of panel B
  plot_layout(guides = "collect") + # merge the legends
  plot_annotation(tag_levels = "A") # add A and B

# Save -------------------------------------------------------------------
ggsave(
  here::here(output_directory, "krt_summary.pdf"),
  krt_plot,
  width = 120,
  height = 90,
  units = "mm",
  device = cairo_pdf
)
ggsave(
  here::here(output_directory, "krt_summary.png"),
  krt_plot,
  width = 120,
  height = 90,
  units = "mm",
  dpi = 600,
  bg = "white"
)
