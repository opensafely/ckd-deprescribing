###########################################################################
# Test data for dataset_definition_baseline_meds.py
#
# This test checks the performance of add_distinct_dmd_columns(), which is
# the main component of dataset_definition_baseline_meds.py
#
# Note: as dataset_definition_baseline_meds filters to patients in
# dataset_inex_ckd_cohort_processed_{chapter}.arrow, patient IDs here must also
# appear in that dataset, and the index dates below are taken from it.
# If the dummy cohort is regenerated, check these still match. This test
# can only be performed locally, as will not know patient IDs/dates in real data.
# 
# parameters set: ckd_stage g4, bnf_chapter 2, n_slots 3
#
# opensafely exec ehrql:v1 assure analysis/dataset_definition/test_dataset_definition_baseline_meds.py -- --ckd_stage g4 --bnf_chapter 2 --n_slots 3
###########################################################################

from datetime import date

from dataset_definition_baseline_meds import dataset  # noqa: F401

test_data = {

    5: {    # index date 2024-03-22. One prescription either side of the 90 and 180 day window edges

        "medications": [ # many rows per patient
            {
                "date": date(2024, 3, 23), # day after index date - should not be counted
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
            {
                "date": date(2023, 12, 24), # 89 days before index - last day of 90 day window, gets a slot
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
            {
                "date": date(2023, 12, 23), # 90 days before index - outside 90, so no slot
                "dmd_code": "42208411000001100", # Digitoxin 100microgram tablets (chapter 2)
            },
            {
                "date": date(2023, 9, 25), # 179 days before index - last day of 180 day window, counted in dates
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
            {
                "date": date(2023, 9, 24), # 180 days before index - should not be counted
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
        ],

        "expected_in_population": True,
        "expected_columns": {
            "med2_num_distdmd_90": 1,
            "med2_dmd_code_1": "42208711000001106",
            "med2_num_distdates_1": 2,
            "med2_date_first_1": date(2023, 9, 25),
            "med2_date_last_1": date(2023, 12, 24),
            "med2_dmd_code_2": None,
            "med2_num_distdates_2": 0,
            "med2_date_first_2": None,
            "med2_date_last_2": None,
        },
    },


    6: {    # index date 2022-05-04. Duplicated date and code, plus a different code on the same date

        "medications": [ # many rows per patient
            {
                "date": date(2022, 4, 24),
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
            {
                "date": date(2022, 4, 24), # same date and code - counted once in dates
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
            {
                "date": date(2022, 4, 24), # same date, different code - lower dmd code so goes in slot 2
                "dmd_code": "42208411000001100", # Digitoxin 100microgram tablets (chapter 2)
            },
        ],

        "expected_in_population": True,
        "expected_columns": {
            "med2_num_distdmd_90": 2,
            "med2_dmd_code_1": "42208711000001106",
            "med2_num_distdates_1": 1,
            "med2_date_first_1": date(2022, 4, 24),
            "med2_date_last_1": date(2022, 4, 24),
            "med2_dmd_code_2": "42208411000001100",
            "med2_num_distdates_2": 1,
            "med2_date_first_2": date(2022, 4, 24),
            "med2_date_last_2": date(2022, 4, 24),
            "med2_dmd_code_3": None,
        },
    },


    15: {   # index date 2023-09-06. Four chapter 2 codes in 90 days - only the 3 most recent get slots

        "medications": [ # many rows per patient
            {
                "date": date(2023, 9, 1), # most recent - slot 1
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
            {
                "date": date(2023, 8, 1), # slot 2
                "dmd_code": "42208411000001100", # Digitoxin 100microgram tablets (chapter 2)
            },
            {
                "date": date(2023, 7, 1), # slot 3
                "dmd_code": "42208511000001101", # Digoxin 125microgram tablets (chapter 2)
            },
            {
                "date": date(2023, 4, 1), # 158 days before index - same code as slot 3, counted in its dates
                "dmd_code": "42208511000001101", # Digoxin 125microgram tablets (chapter 2)
            },
            {
                "date": date(2023, 6, 15), # least recent code in 90 days - dropped as over n_slots
                "dmd_code": "23985011000001108", # Perindopril erbumine 4mg / Amlodipine 5mg tablets (chapter 2)
            },
            {
                "date": date(2023, 9, 5), # not chapter 2 - should be ignored
                "dmd_code": "8025411000001104", # Melatonin 2mg modified-release tablets (chapter 4)
            },
        ],

        "expected_in_population": True,
        "expected_columns": {
            "med2_num_distdmd_90": 4,
            "med2_dmd_code_1": "42208711000001106",
            "med2_num_distdates_1": 1,
            "med2_date_first_1": date(2023, 9, 1),
            "med2_date_last_1": date(2023, 9, 1),
            "med2_dmd_code_2": "42208411000001100",
            "med2_num_distdates_2": 1,
            "med2_date_first_2": date(2023, 8, 1),
            "med2_date_last_2": date(2023, 8, 1),
            "med2_dmd_code_3": "42208511000001101",
            "med2_num_distdates_3": 2,
            "med2_date_first_3": date(2023, 4, 1),
            "med2_date_last_3": date(2023, 7, 1),
        },
    },


    25: {   # index date 2022-05-16. No prescriptions - counts 0 and slots empty

        "medications": [],

        "expected_in_population": True,
        "expected_columns": {
            "med2_num_distdmd_90": 0,
            "med2_dmd_code_1": None,
            "med2_num_distdates_1": 0,
            "med2_date_first_1": None,
            "med2_date_last_1": None,
        },
    },


    999: {  # not in dataset_inex_ckd_cohort_processed_g4.arrow - not in population

        "medications": [
            {
                "date": date(2022, 3, 1),
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
        ],

        "expected_in_population": False,
    },

}
