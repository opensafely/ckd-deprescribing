##########################################################################
# This script does the following:
# 1. Reads in the parameters from the .yaml
# 2. Defines the population as those present after ckd_cohort processing
# 3. Calls add_distinct_dmd_columns() to pull prescriptions for each bnfchapter.
#
# Output: dataset_baseline_meds_bnf{chapter}_{ckd_stage}.arrow
# Test: test_dataset_definition_baseline_meds.py
##########################################################################

import datetime

from ehrql import create_dataset, get_parameter, table_from_file
from fn_baseline_meds_variables import add_distinct_dmd_columns

# Read the .yaml parameters
ckd_stage = get_parameter(name="ckd_stage", type=str, default="")
bnf_chapter = get_parameter(name="bnf_chapter", type=int)
n_slots = get_parameter(name="n_slots", type=int)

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