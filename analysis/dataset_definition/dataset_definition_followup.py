##########################################################################
# This script does the following:
# 1. Reads in the CKD stage from the --ckd_stage parameter in the .yaml
# 2. Defines the population: data/dataset_inex_ckd_cohort_processed_{ckd_stage}.arrow
# 3. Runs the followup logic as defined in fn_followup.py
#
# Output: output/dataset_followup_{ckd_stage}.arrow
# Test: test_dataset_definition_followup.py
##########################################################################

import datetime

from ehrql import create_dataset, get_parameter, table_from_file
from fn_followup import add_followup_columns

# Read the .yaml parameter
ckd_stage = get_parameter(name="ckd_stage", type=str, default="")

# population denominator = present after ckd cohort processing
ckd_cohort = table_from_file(
    f"output/data/dataset_inex_ckd_cohort_processed_{ckd_stage}.arrow",
    columns={
        "inex_ckd_date_index_date": datetime.date
    }
)

# initialise the dataset
dataset = create_dataset()
dataset.define_population(ckd_cohort.exists_for_patient())

# add follow-up columns to the dataset
add_followup_columns(
    dataset=dataset,
    index_date=ckd_cohort.inex_ckd_date_index_date
)