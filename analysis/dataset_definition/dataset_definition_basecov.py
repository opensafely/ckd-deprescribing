##########################################################################
# This script does the following:
# 1. Reads in the CKD stage from the --ckd_stage parameter
# 2. Defines the population: dataset_inex_ckd_cohort_processed_{ckd_stage}.arrow
# 3. Calls add_basecov_columns () to add covariate columns at each person's 
#    index date
#
# Output: dataset_basecov_{ckd_stage}.arrow
# Test: test_dataset_definition_basecov.py
##########################################################################

from ehrql import create_dataset, table_from_file, get_parameter
from fn_basecov import add_basecov_columns
import datetime

# Read the .yaml parameter
ckd_stage = get_parameter(name="ckd_stage", type=str, default="")

# Population = present in the ckd_cohorts
ckd_cohort = table_from_file(
    f"output/data/dataset_inex_ckd_cohort_processed_{ckd_stage}.arrow",
    columns={
        "inex_ckd_date_index_date": datetime.date,
        "inex_dem_num_age": float,
        "inex_dem_cat_sex": str
    }
)

# initialise new dataset
dataset = create_dataset()
dataset.define_population(ckd_cohort.exists_for_patient())

# add baseline covariates to the dataset
add_basecov_columns(
    dataset=dataset,
    index_date=ckd_cohort.inex_ckd_date_index_date,
    age=ckd_cohort.inex_dem_num_age,
    sex=ckd_cohort.inex_dem_cat_sex
)
