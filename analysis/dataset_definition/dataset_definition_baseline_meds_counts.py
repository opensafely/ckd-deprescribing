##########################################################################
# This script does the following:
# 1. Reads in the CKD stage from the --ckd_stage parameter in the .yaml
# 2. Defines the population: dataset_inex_ckd_cohort_processed_{ckd_stage}.arrow
# 3. Calls add_med_count_columns() to create counts of meds in each of the 
#    BNF chapters included prior to the index date
#
# Output: dataset_baseline_meds_counts_{ckd_stage}.arrow
# Test: test_dataset_definition_baseline_meds_counts.py
##########################################################################

from ehrql import create_dataset, table_from_file, get_parameter
from fn_baseline_meds_variables import add_med_count_columns
import datetime

# Read the .yaml parameter
ckd_stage = get_parameter(name="ckd_stage", type=str, default="")

# population = present in the ckd cohorts
ckd_cohort = table_from_file(
    f"output/data/dataset_inex_ckd_cohort_processed_{ckd_stage}.arrow",
    columns={
        "inex_ckd_date_index_date": datetime.date
    }
)

# initialise the dataset
dataset = create_dataset()
dataset.define_population(ckd_cohort.exists_for_patient())

# add the counts of medications 
add_med_count_columns(
    dataset=dataset,
    index_date=ckd_cohort.inex_ckd_date_index_date
)