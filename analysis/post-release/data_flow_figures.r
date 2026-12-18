##########################################################################
# This script does the following:
# 1. Loads the released data flow tables for each CKD stage from release/
# 2. Keeps one copy of the rows shared before the second pass
# 3. Builds a flow chart that starts as one column and splits by stage
# 4. Saves the figure to release/processed/
# 5. Also compiles a full table to go in supplement alongside flow
##########################################################################

###########################################################################
# Setup
##########################################################################

# Import libraries -------------------------------------------------------
library(fs)
library(here)
library(tidyverse)
library(jsonlite)
library(consort)
library(grid)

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
# Load data
##########################################################################

# Load in the data flow files and add phase, stage and derive exclusions -----
flow <- data.frame()
stage_labels <- c()

for (stage_name in stages) {
  stage_labels[stage_name] <- paste0(
    "eGFR <",
    config$ckd_stages[[stage_name]]$upper
  )

  stage_flow <- read_csv(
    # here::here(input_test, paste0("data_flow_", stage_name, ".csv")), # for testing
    here::here(input_directory, paste0("data_flow_", stage_name, ".csv")), # for real data
    col_types = cols(Description = col_character(), N = col_integer())
  ) |>
    mutate(
      phase = case_when(
        str_detect(
          Description,
          "^Preprocessed|^Quality Assurance|^First pass: (Sex|Could be aged|Alive)"
        ) ~ "QA Demographics",
        str_detect(Description, "^First pass") ~ "First pass",
        str_detect(Description, "^Second pass") ~ "Second pass",
        str_detect(
          Description,
          "^CKD cohort: (Resolved|Second eGFR|Earlier eGFR)"
        ) ~ "Confirmed",
        str_detect(Description, "^CKD cohort") ~ "CKD cohort",
        TRUE ~ "Start"
      ),
      # 'which' returns the row position when true, in this case row 11
      split_row = which(phase == "Second pass"),
      # label all rows prior to Second pass as "all"
      stage = if_else(row_number() < split_row, "all", stage_name),
      n_excluded_derived = lag(N) - N
    ) |>
    select(-split_row)

  flow <- bind_rows(flow, stage_flow)
}

# Keep one copy of the shared rows ------------------------------------------
flow <- flow |> distinct()

###########################################################################
# Labels
##########################################################################
# Figure and table labels and collapsed groups ------------------
# \u{2265} is the code for ≥
flow_labels <- tribble(
  ~Description                                                                   , ~label                                                                            , ~group                                              , ~table_label                                                                                                     ,
  "Registered at a TPP practice at any point in the study window"                , "Registered with a TPP practice during the study window"                          , NA                                                  , "Registered with a TPP practice during the study window"                                                         ,
  "Preprocessed: Removed rows with missing patient_id"                           , "Missing patient ID"                                                              , "Failed data quality checks"                        , "Patient ID recorded"                                                                                            ,
  "Quality Assurance: Date of birth not missing"                                 , "Missing date of birth"                                                           , "Failed data quality checks"                        , "Date of birth recorded"                                                                                         ,
  "Quality Assurance: Date of birth before date of death"                        , "Date of death before date of birth"                                              , "Failed data quality checks"                        , "Date of birth before date of death"                                                                             ,
  "Quality Assurance: Date of birth not in future"                               , "Date of birth in the future"                                                     , "Failed data quality checks"                        , "Date of birth not in the future"                                                                                ,
  "Quality Assurance: Date of death not in future"                               , "Date of death in the future"                                                     , "Failed data quality checks"                        , "Date of death not in the future"                                                                                ,
  "First pass: Sex recorded as male or female"                                   , "Sex not male or female"                                                          , NA                                                  , "Sex recorded as male or female"                                                                                 ,
  "First pass: Could be aged 18-110 during the study window"                     , "Could not be aged 18-110 during the study window"                                , NA                                                  , "Could be aged 18-110 during the study window"                                                                   ,
  "First pass: Alive at study window start"                                      , "Not alive at study window start"                                                 , NA                                                  , "Alive at study window start"                                                                                    ,
  "First pass: Two creatinine values consistent with eGFR <60, >=90 days apart"  , "No two creatinines \u{2265}90 days apart that could be consistent with eGFR <60" , NA                                                  , "Two creatinines \u{2265}90 days apart that could be consistent with eGFR <60"                                   ,
  "Second pass: Two eGFRs <30 >=90 days apart, second in study window"           , "No two eGFRs <30 \u{2265}90 days apart with the later one in the study window"   , NA                                                  , "Any two eGFRs below the threshold \u{2265}90 days apart, later one in the study window"                         ,
  "Second pass: Two eGFRs <15 >=90 days apart, second in study window"           , "No two eGFRs <15 \u{2265}90 days apart with the later one in the study window"   , NA                                                  , "Any two eGFRs below the threshold \u{2265}90 days apart, later one in the study window"                         ,
  "CKD cohort: Resolved within 6 loop restarts"                                  , "eGFR repeatedly fluctuated around the threshold"                                 , NA                                                  , "eGFR did not repeatedly fluctuate around the threshold"                                                         ,
  "CKD cohort: Second eGFR <30 >=90 days after the first found during the loop"  , "eGFR rose to \u{2265}30 with no later sustained {stage}"                         , NA                                                  , "Sustained eGFR below the threshold confirmed (second eGFR below the threshold \u{2265}90 days after the first)" ,
  "CKD cohort: Second eGFR <15 >=90 days after the first found during the loop"  , "eGFR rose to \u{2265}15 with no later sustained {stage}"                         , NA                                                  , "Sustained eGFR below the threshold confirmed (second eGFR below the threshold \u{2265}90 days after the first)" ,
  "CKD cohort: Earlier eGFR >=30 found (i.e. incident)"                          , "Earliest recorded eGFR already <30"                                              , NA                                                  , "Earliest recorded eGFR at or above the threshold"                                                               ,
  "CKD cohort: Earlier eGFR >=15 found (i.e. incident)"                          , "Earliest recorded eGFR already <15"                                              , NA                                                  , "Earliest recorded eGFR at or above the threshold"                                                               ,
  "CKD cohort: Index date within study window"                                   , "Index date outside the study window"                                             , "Index date before the study window"   , "Index date within the study window"                                             ,
  "CKD cohort: Registered on index date"                                         , "Not registered on index date"                                                    , "Did not meet demographic or registration criteria at index date" , "Registered on index date"                                                                                       ,
  "CKD cohort: Registered for 12+ months on index date"                          , "Registered <12 months on index date"                                             , "Did not meet demographic or registration criteria at index date" , "Registered for \u{2265}12 months on index date"                                                                 ,
  "CKD cohort: Single registration spans all qualifying eGFR measurements"       , "Qualifying eGFRs span more than one registration"                                , "Did not meet demographic or registration criteria at index date" , "Single registration spans all qualifying eGFRs"                                                                 ,
  "CKD cohort: Alive at index date"                                              , "Not alive at index date"                                                         , "Did not meet demographic or registration criteria at index date" , "Alive at index date"                                                                                            ,
  "CKD cohort: Aged between 18 and 110 on index date"                            , "Not aged 18-110 on index date"                                                   , "Did not meet demographic or registration criteria at index date" , "Aged 18-110 on index date"                                                                                      ,
  "CKD cohort: Most recent primary care KRT code before index is not dialysis"   , "Previous dialysis"                                                               , "KRT before index date"                              , "No dialysis before index date"                                                                                         ,
  "CKD cohort: Most recent primary care KRT code before index is not transplant" , "Previous kidney transplant"                                                      , "KRT before index date"                              , "No kidney transplant before index date"
)

flow <- flow |>
  left_join(flow_labels, by = "Description")

###########################################################################
# Box text
##########################################################################

# Give a label/title for each main box (phase) ------------------------------
main_titles <- tribble(
  ~phase            , ~title                                                                                       ,
  "Start"           , "Registered with a TPP practice during the study window"                                     ,
  "QA Demographics" , "Passed data quality and initial demographic checks"                                         ,
  "First pass"      , "Possible CKD\n(passed creatinine screen)"                                                   ,
  "Second pass"     , "Any two {stage} \u{2265}90 days apart, later one in the study window\n(passed eGFR screen)" ,
  "Confirmed"       , "Confirmed date of first sustained {stage}\n(index date)"                              ,
  "CKD cohort"      , "Final cohort\n(first sustained {stage} within the study window)"
)

# Exclusion lines contains the text for each of the grouped exclusions with their N
exclusion_lines <- flow |>
  filter(phase != "Start") |>
  mutate(
    side_label = coalesce(group, label), # coalesce uses group or label if group = NA
    side_label = str_replace(
      side_label,
      "\\{stage\\}",
      stage_labels[stage]
    )
  ) |>
  summarise(
    n_excluded = sum(n_excluded_derived),
    .by = c(stage, phase, side_label) # rows that share a side_label collapse down
  ) |>
  mutate(
    line = paste0(
      "\u2022 ",
      side_label,
      " (n = ",
      scales::comma(n_excluded),
      ")"
    )
  ) # add the bullet point, and the n to each line

# Then add the total exclusion to top of each side box text ---------------
side_boxes <- exclusion_lines |>
  summarise(
    n_excluded_total = sum(n_excluded),
    lines = paste0(line, collapse = "\n"),
    .by = c(stage, phase)
  ) |>
  mutate(
    side_text = paste0(
      "Excluded (n = ",
      scales::comma(n_excluded_total),
      ")\n",
      lines
    )
  )

# Combine to get text in each box --------------------------------
boxes <- flow |>
  summarise(n_remaining = last(N), .by = c(stage, phase)) |> # the N in each big box
  left_join(main_titles, by = "phase") |> # add in the main text in each big box
  left_join(side_boxes, by = c("stage", "phase")) |> # add n_excluded total and side box text
  mutate(
    title = str_replace(title, "\\{stage\\}", stage_labels[stage]), # replace {stage} with the stage label,
    main_text = paste0(title, "\nn = ", scales::comma(n_remaining)) # add the n to the main text
  ) |>
  arrange(match(stage, stages)) # puts the arms in the order set in the ckd_config

# And then label each box
start <- boxes |> filter(phase == "Start")
qa_demographics <- boxes |> filter(phase == "QA Demographics")
first_pass <- boxes |> filter(phase == "First pass")
second_pass <- boxes |> filter(phase == "Second pass")
confirmed <- boxes |> filter(phase == "Confirmed")
ckd_cohort <- boxes |> filter(phase == "CKD cohort")

###########################################################################
# Flow chart
##########################################################################

message("Draw the flow chart")
main_width <- 30
side_width <- 45

set_consort_defaults(txt_gp = gpar(fontsize = 7))

flow_chart <- add_box(txt = start$main_text, text_width = main_width) |>
  add_side_box(txt = qa_demographics$side_text, text_width = side_width) |>
  add_box(txt = qa_demographics$main_text, text_width = main_width) |>
  add_side_box(txt = first_pass$side_text, text_width = side_width) |>
  add_box(txt = first_pass$main_text, text_width = main_width) |>
  add_split(
    txt = paste0(stage_labels[stages], " group"),
    box_gp = gpar(lty = "dashed"),
    txt_gp = gpar(fontsize = 7, fontface = "bold")
  ) |>
  add_side_box(txt = second_pass$side_text, text_width = side_width) |>
  add_box(txt = second_pass$main_text, text_width = 35) |>
  add_side_box(txt = confirmed$side_text, text_width = side_width) |>
  add_box(txt = confirmed$main_text, text_width = main_width) |>
  add_side_box(txt = ckd_cohort$side_text, text_width = side_width) |>
  add_box(txt = ckd_cohort$main_text, text_width = main_width)

flow_grid <- build_grid(flow_chart)

# Figure size from the chart's natural size -----------------------------
fig_size <- attr(flow_grid, "size")

grid.draw(flow_grid)

# Save -------------------------------------------------------------------
ggsave(
  here::here(output_directory, "data_flow.pdf"),
  flow_grid,
  width = fig_size$width + 0.4,
  height = fig_size$height,
  units = "in",
  device = cairo_pdf # needed to render >=
)
ggsave(
  here::here(output_directory, "data_flow.png"),
  flow_grid,
  width = fig_size$width,
  height = fig_size$height,
  units = "in",
  dpi = 600,
  bg = "white"
)

###########################################################################
# Table
##########################################################################

# One row per step, one column per stage with the number remaining --------
flow_table <- flow |>
  select(table_label, stage, N) |>
  pivot_wider(names_from = stage, values_from = N) # columns: all, g4, g5

# Rows before the split are shared, so copy the "all" number into each stage
for (stage_name in stages) {
  flow_table[[stage_name]] <- coalesce(flow_table[[stage_name]], flow_table$all)
}

flow_table <- flow_table |>
  select(table_label, all_of(stages)) # drop the "all" column

# Rename {stage} to eGFR <X.
names(flow_table) <- c(
  "table_label",
  stage_labels[stages]
)

write_csv(flow_table, path(output_directory, "data_flow_table.csv"))
