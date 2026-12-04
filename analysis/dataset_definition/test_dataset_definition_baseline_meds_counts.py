###########################################################################
# Test data for dataset_definition_baseline_meds_counts.py
#
# This test checks the performance of add_med_count_columns(), which is
# the main component of dataset_definition_baseline_meds_counts.py
#
# Note: as dataset_definition_baseline_meds_counts filters to patients in
# dataset_inex_ckd_cohort_processed_g4.arrow, patient IDs here must also
# appear in that dataset, and the index dates below are taken from it.
# If the dummy cohort is regenerated, check these still match. This test
# can only be performed locally, as will not know patient IDs/dates in real data.
#
# opensafely exec ehrql:v1 assure analysis/dataset_definition/test_dataset_definition_baseline_meds_counts.py -- --ckd_stage g4
###########################################################################

from datetime import date
from dataset_definition_baseline_meds_counts import dataset

test_data = {

    5: {    # index date 2024-03-22. One prescription either side of each lookback window edge

        "medications": [ # many rows per patient
            {
                "date": date(2024, 3, 23), # day after index date - should not be counted
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
            {
                "date": date(2024, 3, 22), # index date - counted in all windows
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
            {
                "date": date(2024, 2, 22), # 29 days before index - last day of 30 day window
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
            {
                "date": date(2024, 2, 21), # 30 days before index - outside 30, inside 60
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
            {
                "date": date(2024, 1, 23), # 59 days before index - last day of 60 day window
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
            {
                "date": date(2024, 1, 22), # 60 days before index - outside 60, inside 90
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
            {
                "date": date(2023, 12, 24), # 89 days before index - last day of 90 day window
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
            {
                "date": date(2023, 12, 23), # 90 days before index - outside 90, inside 180
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
            {
                "date": date(2023, 9, 25), # 179 days before index - last day of 180 day window
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
            {
                "date": date(2023, 9, 24), # 180 days before index - should not be counted
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
        ],

        "expected_in_population": True,
        "expected_columns": {
            "med_num_all_2_30": 2,
            "med_num_all_2_60": 4,
            "med_num_all_2_90": 6,
            "med_num_all_2_180": 8,
            "med_num_distdmd_2_30": 1,
            "med_num_distdmd_2_60": 1,
            "med_num_distdmd_2_90": 1,
            "med_num_distdmd_2_180": 1,
            "med_num_distbnf_2_90": 1,
            "med_num_distbnf_2_180": 1,
            "med_num_all_any_180": 8,
        },
    },


    6: {    # index date 2022-05-04. Duplicated date and code, plus a different code on the same date

        "medications": [ # many rows per patient
            {
                "date": date(2022, 4, 24),
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
            {
                "date": date(2022, 4, 24), # same date and code - counted again in all, not in distinct
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
            {
                "date": date(2022, 4, 24), # same date, different code
                "dmd_code": "42208411000001100", # Digitoxin 100microgram tablets (chapter 2)
            },
        ],

        "expected_in_population": True,
        "expected_columns": {
            "med_num_all_2_30": 3,
            "med_num_distdmd_2_30": 2,
            "med_num_distbnf_2_90": 2,
            "med_num_distbnf_2_180": 2,
            "med_num_all_any_180": 3,
        },
    },


    15: {   # index date 2023-09-06. One prescription in each of the other chapters, plus a code in no chapter codelist

        "medications": [ # many rows per patient
            {
                "date": date(2023, 9, 1),
                "dmd_code": "4859911000001108", # Alexitol sodium 360mg tablets (chapter 1)
            },
            {
                "date": date(2023, 9, 1),
                "dmd_code": "42292111000001109", # Bambuterol 10mg tablets (chapter 3)
            },
            {
                "date": date(2023, 9, 1),
                "dmd_code": "8025411000001104", # Melatonin 2mg modified-release tablets (chapter 4)
            },
            {
                "date": date(2023, 9, 1),
                "dmd_code": "36047011000001105", # Insulin aspart 100units/ml solution for injection 10ml vials (chapter 6)
            },
            {
                "date": date(2023, 9, 1),
                "dmd_code": "36133711000001105", # Carboprost 250micrograms/1ml solution for injection ampoules (chapter 7)
            },
            {
                "date": date(2023, 9, 1),
                "dmd_code": "4427411000001103", # Calcium folinate 3mg/1ml solution for injection ampoules (chapter 8)
            },
            {
                "date": date(2023, 9, 1),
                "dmd_code": "17313211000001100", # Ferrous citrate 62mg tablets (chapter 9)
            },
            {
                "date": date(2023, 9, 1),
                "dmd_code": "42112011000001107", # Tenoxicam 20mg tablets (chapter 10)
            },
            {
                "date": date(2023, 9, 1),
                "dmd_code": "10000000000000001", # made-up code, not in any chapter codelist
            },
        ],

        "expected_in_population": True,
        "expected_columns": {
            "med_num_all_1_30": 1,
            "med_num_all_2_30": 0,
            "med_num_all_3_30": 1,
            "med_num_all_4_30": 1,
            "med_num_all_6_30": 1,
            "med_num_all_7_30": 1,
            "med_num_all_8_30": 1,
            "med_num_all_9_30": 1,
            "med_num_all_10_30": 1,
            "med_num_all_any_180": 9, # 8 chapter codes + 1 code in no chapter codelist
        },
    },


    25: {   # index date 2022-05-16. No prescriptions - counts should be 0

        "medications": [],

        "expected_in_population": True,
        "expected_columns": {
            "med_num_all_2_180": 0,
            "med_num_distdmd_2_180": 0,
            "med_num_distbnf_2_180": 0,
            "med_num_all_any_180": 0,
        },
    },


    30: {   # index date 2023-04-24. One prescription either side of the 7 and 14 day window edges

        "medications": [ # many rows per patient
            {
                "date": date(2023, 4, 25), # day after index date - should not be counted
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
            {
                "date": date(2023, 4, 24), # index date - counted in all windows
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
            {
                "date": date(2023, 4, 18), # 6 days before index - last day of 7 day window
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
            {
                "date": date(2023, 4, 17), # 7 days before index - outside 7, inside 14
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
            {
                "date": date(2023, 4, 11), # 13 days before index - last day of 14 day window
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
            {
                "date": date(2023, 4, 10), # 14 days before index - outside 14, inside 30
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2)
            },
        ],

        "expected_in_population": True,
        "expected_columns": {
            "med_num_all_2_7": 2,
            "med_num_all_2_14": 4,
            "med_num_all_2_30": 5,
            "med_num_distdmd_2_7": 1,
            "med_num_distdmd_2_14": 1,
            "med_num_all_any_180": 5,
        },
    },


    38: {   # index date 2024-11-27. Two dm+d codes for the same substance in 90 days, plus a different substance in days 91-180

        "medications": [ # many rows per patient
            {
                "date": date(2024, 11, 20), # 7 days before index - inside 90 day window
                "dmd_code": "42208711000001106", # Digoxin 62.5microgram tablets (chapter 2, substance 0201010F0)
            },
            {
                "date": date(2024, 10, 1), # 57 days before index - inside 90 day window
                "dmd_code": "42208511000001101", # Digoxin 125microgram tablets (chapter 2, substance 0201010F0)
            },
            {
                "date": date(2024, 7, 1), # 149 days before index - outside 90, inside 180
                "dmd_code": "42208411000001100", # Digitoxin 100microgram tablets (chapter 2, substance 0201010D0)
            },
        ],

        "expected_in_population": True,
        "expected_columns": {
            "med_num_all_2_90": 2,
            "med_num_distdmd_2_90": 2,
            "med_num_distbnf_2_90": 1,
            "med_num_all_2_180": 3,
            "med_num_distdmd_2_180": 3,
            "med_num_distbnf_2_180": 2,
            "med_num_all_any_180": 3,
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
