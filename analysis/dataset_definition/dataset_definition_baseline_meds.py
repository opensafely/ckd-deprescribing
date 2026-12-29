##########################################################################
# This script does the following:
# 1. Reads in the parameters from the .yaml
# 2. Reads the relevant bnf chapter / ckd stage slot_cap and stores as n_slots
# 3. Defines the population as those present after ckd_cohort processing
# 4. Calls add_distinct_dmd_columns() to pull prescriptions
#
# Output: dataset_baseline_meds_bnf{chapter}_{ckd_stage}.arrow
# Test: test_dataset_definition_baseline_meds.py
##########################################################################

import datetime
import json

from ehrql import create_dataset, get_parameter, table_from_file
from fn_baseline_meds_variables import add_distinct_dmd_columns

# Read the .yaml parameters
ckd_stage = get_parameter(name="ckd_stage", type=str, default="")
bnf_chapter = get_parameter(name="bnf_chapter", type=int)
n_slots = get_parameter(name="n_slots", type=int, default=0)

# If n_slots is not specified, read from the slot_caps.json file
# n_slots kept as a parameter to allow for testing
if n_slots == 0:
    with open("output/data_descriptions/process_baseline_meds_counts/slot_caps.json") as f:
        slot_caps = json.load(f)
    for row in slot_caps:
        if row["ckd_stage"] == ckd_stage and row["bnf_chapter"] == bnf_chapter:
            n_slots = row["p100_round5"]

# population denominator = processed ckd cohort
ckd_cohort = table_from_file(
    f"output/data/dataset_inex_ckd_cohort_processed_{ckd_stage}.arrow",
    columns={
        "inex_ckd_date_index_date": datetime.date
    }
)

# initialise new dataset
dataset = create_dataset()
dataset.define_population(ckd_cohort.exists_for_patient())

# add wide format prescription columns
add_distinct_dmd_columns(
    dataset=dataset,
    index_date=ckd_cohort.inex_ckd_date_index_date,
    chapter=bnf_chapter,
    n_slots=n_slots
)