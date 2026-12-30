##########################################################################
# This script does the following:
# 1. Loads the released data_flow_*.csv and secondary_krt_summary.csv
# 2. Plots the KRT exclusions as stacked bars (% of incident CKD cohort)
##########################################################################

###########################################################################
# Setup
##########################################################################

# Import libraries -------------------------------------------------------
library(fs)
library(here)
library(tidyverse)
library(jsonlite)
library(ggrepel)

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
# Load primary care KRT data
##########################################################################
primary_krt <- data.frame()

for (stage_name in stages) {
  flow <- read_csv(
    # here::here(input_test, paste0("data_flow_", stage_name, ".csv")), # for testing
    here::here(input_directory, paste0("data_flow_", stage_name, ".csv")), # for real data
    col_types = cols(Description = col_character(), N = col_integer())
  )

  # Pull the relevant lines' N from the flows
  n_incident <- flow$N[str_detect(flow$Description, "Aged between 18 and 110")]
  n_no_dialysis <- flow$N[str_detect(flow$Description, "not dialysis")]
  n_cohort <- flow$N[str_detect(flow$Description, "not transplant")]

  primary_krt <- bind_rows(
    primary_krt,
    data.frame(
      stage = stage_name,
      n_incident = n_incident,
      primary_dialysis = n_incident - n_no_dialysis, # the number excluded
      primary_transplant = n_no_dialysis - n_cohort, # the number excluded
      n_cohort = n_cohort
    )
  )
}

###########################################################################
# Load secondary care KRT data and combine with primary
##########################################################################
krt_counts <- read_csv(
  # here::here(input_test, "secondary_krt_summary.csv"), # for testing
  here::here(input_directory, "secondary_krt_summary.csv"), # for real data
  col_types = cols(
    secondary_care_krt_type = col_character(),
    n = col_integer(),
    stage = col_character()
  )
) |>
  filter(secondary_care_krt_type %in% c("dialysis", "transplant")) |> # others not needed
  pivot_wider(
    names_from = secondary_care_krt_type,
    values_from = n,
    names_prefix = "secondary_" # makes a secondary_dialysis and secondary_transplant column
  ) |>
  left_join(primary_krt, by = "stage") |>
  mutate(
    no_krt = n_cohort - secondary_dialysis - secondary_transplant,
    stage = paste("CKD", str_replace(stage, "^g", "G")) # g4 -> CKD G4)
  )

###########################################################################
# Data for the figure
##########################################################################
bar_lookup <- tribble(
  ~krt_group             , ~bar ,
  "n_cohort"             ,    1 ,
  "primary_dialysis"     ,    1 ,
  "primary_transplant"   ,    1 ,
  "no_krt"               ,    2 ,
  "secondary_dialysis"   ,    2 ,
  "secondary_transplant" ,    2 ,
  "no_krt"               ,    3
) # allocate each value to one of the 3 bars in the planned graph

# This makes a long table with columns stage, n_incident (the denominators), and then
# the various krt_group(ings) and each n
krt_long <- krt_counts |>
  pivot_longer(-c(stage, n_incident), names_to = "krt_group", values_to = "n")

# One row per block, stacked from the bottom in the lookup order
krt_bars <- bar_lookup |>
  left_join(krt_long, by = "krt_group", relationship = "many-to-many") |> # combine the bar groups
  mutate(pct = 100 * n / n_incident) |> # each n gets a percentage
  mutate(top = cumsum(pct), bottom = top - pct, .by = c(stage, bar))
# then for each stage bar (out of the three), find top and bottom

# One row per stage/bar, with the n total of each and the labels with the correct ns
bar_labels <- krt_bars |>
  summarise(n = sum(n), .by = c(stage, bar)) |>
  mutate(
    label = paste0(
      c("Incident CKD\ncohort", "Analysed\ncohort", "No KRT code\ncohort")[bar],
      "\n(n = ",
      prettyNum(n, big.mark = ","),
      ")"
    )
  )

###########################################################################
# Figure
##########################################################################
krt_plot <- ggplot(krt_bars, aes(x = bar)) +
  geom_rect(
    # geom_col would be easier but stacks alphabetically
    aes(
      xmin = bar - 0.3,
      xmax = bar + 0.3,
      ymin = bottom, # set them the right heights
      ymax = top,
      fill = krt_group
    )
  ) +
  geom_text(
    # % in the middle of blocks big enough to hold it >5%
    data = filter(krt_bars, pct >= 5),
    aes(
      y = (bottom + top) / 2, # text half way up each bar
      label = sprintf("%.1f%%", pct),
      colour = if_else(str_detect(krt_group, "dialysis"), "white", "black") # contrasting
    ),
    size = 5 / .pt
  ) +
  geom_text_repel(
    # this is how to get the % to the right of thinner blocks
    data = filter(krt_bars, pct < 5),
    aes(x = bar + 0.3, y = (bottom + top) / 2, label = sprintf("%.1f%%", pct)),
    nudge_x = 0.1, # puts the text at the end of the lines
    direction = "y",
    hjust = 0,
    size = 5 / .pt,
    segment.size = 0.3, # thickness of line. Def = 0.5 (very thick)
    min.segment.length = 0, # without this no lines appear
    box.padding = 0.1, # keeps the labels close together
    seed = 1 # without this each figure is random
  ) +
  geom_text(
    # bar names with n, drawn here as they differ between panels
    data = bar_labels,
    aes(y = 0, label = label),
    vjust = 1.15, # hangs the text below the x-axis
    size = 4.8 / .pt,
    lineheight = 0.9 # keeps the labels tight
  ) +
  facet_wrap(~stage) + # splits into stages
  scale_fill_manual(
    # the colour coding
    values = c(
      primary_dialysis = "#3b5b7e",
      primary_transplant = "#8fa9c4",
      secondary_dialysis = "#9e4f6a",
      secondary_transplant = "#d4a1b3"
    ),
    labels = c(
      primary_dialysis = "Primary care: dialysis",
      primary_transplant = "Primary care: transplant",
      secondary_dialysis = "Secondary care only: dialysis",
      secondary_transplant = "Secondary care only: transplant"
    ),
    na.value = "#dde3ea" # n_cohort and no_krt: the grey base of the bars
  ) +
  scale_colour_identity() + # tells ggplot to yse the colours
  scale_x_continuous(
    breaks = NULL # no automatic labbelling on x-axis
  ) +
  scale_y_continuous(
    labels = function(x) paste0(x, "%"), # label with %
    expand = expansion(mult = c(0, 0.02)) # put the bars starting at the x-axis
  ) +
  coord_cartesian(clip = "off") + # lets the bar names sit below the axis
  labs(x = NULL, y = "% of incident CKD cohort", fill = NULL) +
  theme_classic(base_size = 6) +
  theme(
    legend.position = "bottom",
    legend.box.spacing = unit(9, "mm"), # room for the bar names
    legend.key.size = unit(3, "mm"), # makes the key boxes nice size
    strip.background = element_blank() # prevents horrible boxes around stage names
  )

# Save -------------------------------------------------------------------
ggsave(
  here::here(output_directory, "krt_summary.pdf"),
  krt_plot,
  width = 120,
  height = 70,
  units = "mm"
)
ggsave(
  here::here(output_directory, "krt_summary.png"),
  krt_plot,
  width = 120,
  height = 70,
  units = "mm",
  dpi = 600,
  bg = "white"
)
