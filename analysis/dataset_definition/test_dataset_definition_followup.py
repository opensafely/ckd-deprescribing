###########################################################################
# Test data for dataset_definition_followup.py
#
# This test checks the performance of add_followup_columns(), which is
# the main component of dataset_definition_followup.py
#
# Note: as dataset_definition_followup filters to patients in
# dataset_inex_ckd_cohort_processed_g4.arrow, patient IDs here must also
# appear in that dataset, and the index dates below are taken from it.
# This test can only be performed locally, as will not know patient IDs/dates in real data.
#
# opensafely exec ehrql:v1 assure analysis/dataset_definition/test_dataset_definition_followup.py -- --ckd_stage g4
###########################################################################

from datetime import date
from dataset_definition_followup import dataset

test_data = {

    55: {    # index date 2022-07-14
        # tests:
        #   - defaults when patient has only an open registration spanning index

        "patients": {
            "date_of_birth": date(1950, 5, 1),
            "sex": "female",
        },
        "clinical_events": [],
        "practice_registrations": [
            {
                "start_date": date(2010, 1, 1),
                "end_date": None,
            },
        ],
        "ons_deaths": {},

        "expected_in_population": True,
        "expected_columns": {
            "fu_date_index": date(2022, 7, 14),
            "fu_date_death_gp": None,
            "fu_date_death_ons": None,
            "fu_date_krt": None,
            "fu_cat_krt_type": None,
            "fu_date_reg1_end": None,
            "fu_date_reg2_start": None,
            "fu_date_reg2_end": None,
            "fu_date_reg3_start": None,
            "fu_date_reg3_end": None,
        },
    },


    5: {    # index date 2024-03-22
        # tests:
        #   - death recorded in GP record only

        "patients": {
            "date_of_birth": date(1952, 1, 1),
            "sex": "male",
            "date_of_death": date(2025, 1, 10),
        },
        "clinical_events": [],
        "practice_registrations": [
            {
                "start_date": date(2010, 1, 1),
                "end_date": None,
            },
        ],
        "ons_deaths": {},

        "expected_in_population": True,
        "expected_columns": {
            "fu_date_index": date(2024, 3, 22),
            "fu_date_death_gp": date(2025, 1, 10),
            "fu_date_death_ons": None,
            "fu_date_krt": None,
            "fu_cat_krt_type": None,
            "fu_date_reg1_end": None,
            "fu_date_reg2_start": None,
            "fu_date_reg2_end": None,
            "fu_date_reg3_start": None,
            "fu_date_reg3_end": None,
        },
    },


    6: {    # index date 2022-05-04
        # tests:
        #   - death recorded in ONS only

        "patients": {
            "date_of_birth": date(1945, 3, 1),
            "sex": "female",
        },
        "clinical_events": [],
        "practice_registrations": [
            {
                "start_date": date(2010, 1, 1),
                "end_date": None,
            },
        ],
        "ons_deaths": {
            "date": date(2023, 2, 1),
        },

        "expected_in_population": True,
        "expected_columns": {
            "fu_date_index": date(2022, 5, 4),
            "fu_date_death_gp": None,
            "fu_date_death_ons": date(2023, 2, 1),
            "fu_date_krt": None,
            "fu_cat_krt_type": None,
            "fu_date_reg1_end": None,
            "fu_date_reg2_start": None,
            "fu_date_reg2_end": None,
            "fu_date_reg3_start": None,
            "fu_date_reg3_end": None,
        },
    },


    15: {    # index date 2023-09-06
        # tests:
        #   - death recorded in both GP record and ONS, on different dates
        #     (both extracted as is; earliest taken in R)

        "patients": {
            "date_of_birth": date(1948, 8, 1),
            "sex": "male",
            "date_of_death": date(2024, 5, 10),
        },
        "clinical_events": [],
        "practice_registrations": [
            {
                "start_date": date(2010, 1, 1),
                "end_date": None,
            },
        ],
        "ons_deaths": {
            "date": date(2024, 5, 3),
        },

        "expected_in_population": True,
        "expected_columns": {
            "fu_date_index": date(2023, 9, 6),
            "fu_date_death_gp": date(2024, 5, 10),
            "fu_date_death_ons": date(2024, 5, 3),
            "fu_date_krt": None,
            "fu_cat_krt_type": None,
            "fu_date_reg1_end": None,
            "fu_date_reg2_start": None,
            "fu_date_reg2_end": None,
            "fu_date_reg3_start": None,
            "fu_date_reg3_end": None,
        },
    },


    25: {    # index date 2022-05-16
        # tests:
        #   - KRT code on index date is not picked up
        #   - first KRT code after index is picked up (transplant, day after index)
        #   - later KRT code ignored

        "patients": {
            "date_of_birth": date(1960, 2, 1),
            "sex": "female",
        },
        "clinical_events": [
            {
                "date": date(2022, 5, 16),
                "snomedct_code": "1035471000000100", # dialysis - on index date
            },
            {
                "date": date(2022, 5, 17),
                "snomedct_code": "1095231000000108", # transplant - day after index
            },
            {
                "date": date(2023, 3, 1),
                "snomedct_code": "1035471000000100", # dialysis - later
            },
        ],
        "practice_registrations": [
            {
                "start_date": date(2010, 1, 1),
                "end_date": None,
            },
        ],
        "ons_deaths": {},

        "expected_in_population": True,
        "expected_columns": {
            "fu_date_index": date(2022, 5, 16),
            "fu_date_death_gp": None,
            "fu_date_death_ons": None,
            "fu_date_krt": date(2022, 5, 17),
            "fu_cat_krt_type": "transplant",
            "fu_date_reg1_end": None,
            "fu_date_reg2_start": None,
            "fu_date_reg2_end": None,
            "fu_date_reg3_start": None,
            "fu_date_reg3_end": None,
        },
    },


    30: {    # index date 2023-04-24
        # tests:
        #   - dialysis code after index

        "patients": {
            "date_of_birth": date(1955, 6, 1),
            "sex": "male",
        },
        "clinical_events": [
            {
                "date": date(2024, 1, 15),
                "snomedct_code": "1035471000000100", # dialysis
            },
        ],
        "practice_registrations": [
            {
                "start_date": date(2010, 1, 1),
                "end_date": None,
            },
        ],
        "ons_deaths": {},

        "expected_in_population": True,
        "expected_columns": {
            "fu_date_index": date(2023, 4, 24),
            "fu_date_death_gp": None,
            "fu_date_death_ons": None,
            "fu_date_krt": date(2024, 1, 15),
            "fu_cat_krt_type": "dialysis",
            "fu_date_reg1_end": None,
            "fu_date_reg2_start": None,
            "fu_date_reg2_end": None,
            "fu_date_reg3_start": None,
            "fu_date_reg3_end": None,
        },
    },


    38: {    # index date 2024-11-27
        # tests:
        #   - reg2 starts on the same day reg1 ends, still open

        "patients": {
            "date_of_birth": date(1950, 9, 1),
            "sex": "female",
        },
        "clinical_events": [],
        "practice_registrations": [
            {
                "start_date": date(2010, 1, 1),
                "end_date": date(2025, 6, 30),
            },
            {
                "start_date": date(2025, 6, 30),
                "end_date": None,
            },
        ],
        "ons_deaths": {},

        "expected_in_population": True,
        "expected_columns": {
            "fu_date_index": date(2024, 11, 27),
            "fu_date_death_gp": None,
            "fu_date_death_ons": None,
            "fu_date_krt": None,
            "fu_cat_krt_type": None,
            "fu_date_reg1_end": date(2025, 6, 30),
            "fu_date_reg2_start": date(2025, 6, 30),
            "fu_date_reg2_end": None,
            "fu_date_reg3_start": None,
            "fu_date_reg3_end": None,
        },
    },


    44: {    # index date 2023-08-19
        # tests:
        #   - reg2 starts the day after reg1 ends
        #   - reg3 starts the day after reg2 ends, still open (two-move chain)

        "patients": {
            "date_of_birth": date(1947, 4, 1),
            "sex": "male",
        },
        "clinical_events": [],
        "practice_registrations": [
            {
                "start_date": date(2010, 1, 1),
                "end_date": date(2024, 2, 29),
            },
            {
                "start_date": date(2024, 3, 1),
                "end_date": date(2024, 12, 31),
            },
            {
                "start_date": date(2025, 1, 1),
                "end_date": None,
            },
        ],
        "ons_deaths": {},

        "expected_in_population": True,
        "expected_columns": {
            "fu_date_index": date(2023, 8, 19),
            "fu_date_death_gp": None,
            "fu_date_death_ons": None,
            "fu_date_krt": None,
            "fu_cat_krt_type": None,
            "fu_date_reg1_end": date(2024, 2, 29),
            "fu_date_reg2_start": date(2024, 3, 1),
            "fu_date_reg2_end": date(2024, 12, 31),
            "fu_date_reg3_start": date(2025, 1, 1),
            "fu_date_reg3_end": None,
        },
    },


    73: {    # index date 2022-12-25
        # tests:
        #   - next registration starts 2 days after reg1 ends, so not linked

        "patients": {
            "date_of_birth": date(1958, 11, 1),
            "sex": "female",
        },
        "clinical_events": [],
        "practice_registrations": [
            {
                "start_date": date(2010, 1, 1),
                "end_date": date(2023, 6, 30),
            },
            {
                "start_date": date(2023, 7, 2),
                "end_date": None,
            },
        ],
        "ons_deaths": {},

        "expected_in_population": True,
        "expected_columns": {
            "fu_date_index": date(2022, 12, 25),
            "fu_date_death_gp": None,
            "fu_date_death_ons": None,
            "fu_date_krt": None,
            "fu_cat_krt_type": None,
            "fu_date_reg1_end": date(2023, 6, 30),
            "fu_date_reg2_start": None,
            "fu_date_reg2_end": None,
            "fu_date_reg3_start": None,
            "fu_date_reg3_end": None,
        },
    },


    76: {    # index date 2023-10-19
        # tests:
        #   - reg2 overlaps reg1 (starts before reg1 ends, ends after)
        #   - no reg3

        "patients": {
            "date_of_birth": date(1953, 7, 1),
            "sex": "male",
        },
        "clinical_events": [],
        "practice_registrations": [
            {
                "start_date": date(2015, 1, 1),
                "end_date": date(2024, 5, 31),
            },
            {
                "start_date": date(2024, 5, 1),
                "end_date": date(2025, 8, 31),
            },
        ],
        "ons_deaths": {},

        "expected_in_population": True,
        "expected_columns": {
            "fu_date_index": date(2023, 10, 19),
            "fu_date_death_gp": None,
            "fu_date_death_ons": None,
            "fu_date_krt": None,
            "fu_cat_krt_type": None,
            "fu_date_reg1_end": date(2024, 5, 31),
            "fu_date_reg2_start": date(2024, 5, 1),
            "fu_date_reg2_end": date(2025, 8, 31),
            "fu_date_reg3_start": None,
            "fu_date_reg3_end": None,
        },
    },

}
