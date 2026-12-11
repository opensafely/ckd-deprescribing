###########################################################################
# Test data for dataset_definition_basecov.py
#
# This test checks the performance of add_basecov_columns(), which is
# the main component of dataset_definition_basecov.py
#
# Note: as dataset_definition_basecov filters to patients in
# dataset_inex_ckd_cohort_processed_g4.arrow, patient IDs here must also
# appear in that dataset, and the index dates below are taken from it.
# Age and sex are pulled through from that dataset too.
# This test can only be performed locally, as will not know patient IDs/dates in real data.
#
# opensafely exec ehrql:v1 assure analysis/dataset_definition/test_dataset_definition_basecov.py -- --ckd_stage g4
###########################################################################

from datetime import date
from dataset_definition_basecov import dataset

test_data = {

    55: {    # index date 2022-07-14
        # tests:
        #   - table_from_file() pulls through age and sex from the ckd cohort
        #   - defaults when patient has no records at all

        "patients": {
            "date_of_birth": date(1950, 5, 1),
            "sex": "female",
        },
        "addresses": [],
        "clinical_events": [],
        "ethnicity_from_sus": {},
        "practice_registrations": [],
        "apcs": [],
        "medications": [],
        "ons_deaths": {},

        "expected_in_population": True,
        "expected_columns": {
            "basecov_num_age": 58,
            "basecov_cat_sex": "female",

            "basecov_cat_ethnicity": "Missing",
            "basecov_cat_imd": None,
            "basecov_cat_region": None,
            "basecov_num_egfr_index": None,
            "basecov_num_uacr": None,
            "basecov_date_uacr": None,
            "basecov_cat_uacr_category": "Missing",
            "basecov_cat_uacr_source": "Missing",
            "basecov_bin_dm": False,
            "basecov_bin_cvd_history": False,
            "basecov_num_cms": 0.213652,
        },
    },


    5: {    # index date 2024-03-22
        # tests:
        #   - multiple ethnicity codes in clinical_events table, one after index
        #   - current active address with IMD 3000
        #   - T1DM code (also in CMS diabetes list)
        #   - CVD via MI in primary care only
        #   - uPCR more recent than uACR -> uPCR used and converted (male)
        #   - CMS: AF code ever, lithium ever prescribed (psychosis)

        "patients": {
            "date_of_birth": date(1952, 1, 1),
            "sex": "male",
        },

        "addresses": [
            {
                "start_date": date(2012, 1, 23),
                "end_date": None,
                "imd_rounded": 3000, # between 0 and 32800 - multiple of 100
                "care_home_is_potential_match": True,
            },
        ],

        "clinical_events": [
            {
                "date": date(2023, 1, 23),
                "snomedct_code": "185988007",       # African caribbean ethnicity - 4
            },
            {
                "date": date(2022, 1, 22),
                "snomedct_code": "40165009"         # Buriats ethnicity - 3
            },
            {
                "date": date(2025, 1, 22),
                "snomedct_code": "56056003"         # Bulgarian ethnicity - 1 (after index)
            },
            {
                "date": date(2024, 1, 23),
                "snomedct_code": "271649006",       # BP in right date range, but null
                "numeric_value": None
            },
            {
                "date": date(2023, 1, 23),
                "snomedct_code": "100171000000100", # first BP that is not null
                "numeric_value": 158
            },
            {
                "date": date(1952, 1, 23),
                "snomedct_code": "190368000"        # type 1 diabetes ages ago - should flag
            },
            {
                "date": date(2023, 1, 23),
                "snomedct_code": "22298006"         # myocardial infarction
            },
            {
                "date": date(2023, 6, 23),
                "snomedct_code": "60621009",        # BMI
                "numeric_value": 30.0
            },
            {
                "date": date(2023, 1, 23),
                "snomedct_code": "1023491000000104", # uACR - older
                "numeric_value": 50
            },
            {
                "date": date(2023, 6, 23),
                "snomedct_code": "1006631000000104", # uPCR - newer
                "numeric_value": 5.31
            },
            {
                "date": date(2021, 1, 22),
                "ctv3_code": "1371.",               # never smoker
            },
            {
                "date": date(2023, 1, 23),
                "ctv3_code": "1372.",               # smoker - most recent
            },
            {
                "date": date(2017, 1, 22),
                "snomedct_code": "49436004",        # atrial fibrillation
            },
            {
                "date": date(2023, 6, 23),
                "snomedct_code": "1000731000000107", # creatinine
                "numeric_value": 150
            },
            {
                "date": date(2023, 6, 23),
                "snomedct_code": "1000731000000107", # creatinine same day
                "numeric_value": 155
            },
            {
                "date": date(2023, 9, 23),
                "snomedct_code": "1000731000000107", # creatinine
                "numeric_value": 160
            },
        ],

        "ethnicity_from_sus": {},

        "practice_registrations": [
            {
                "start_date": date(2012, 1, 23),
                "end_date": None,
                "practice_nuts1_region_name": "North East",
            },
        ],

        "apcs": [
            {
                "admission_date": date(2023, 1, 23),
                "all_diagnoses": "",       # ICD-10 (mi / cva / hf)
                "all_procedures": "",      # OPCS-4 (coronary revasc)
            },
        ],

        "medications": [
            {
                "date": date(2012, 1, 23),
                "dmd_code": "42295711000001101",    # lithium
            },
        ],

        "ons_deaths": {},

        "expected_in_population": True,
        "expected_columns": {
            "basecov_cat_ethnicity": "Black",
            "basecov_cat_imd": "1 (most deprived)",
            "basecov_cat_region": "North East",
            "basecov_num_uacr": 5.31 / 2.655,
            "basecov_date_uacr": date(2023, 6, 23),
            "basecov_cat_uacr_category": "A1",
            "basecov_cat_uacr_source": "uPCR",
            "basecov_bin_dm": True,
            "basecov_bin_cvd_history": True,
            "basecov_num_cms": 0.213652 + 0.334891 + 0.29467 + 0.482469,
        },
    },


    76: {    # index date 2023-10-19
        # tests:
        #   - no snomed ethnicity code - so fall back on ethnicity from sus
        #   - address not spanning index so IMD fails
        #   - registration spans index but region null
        #   - hba1c 48 boundary -> diabetes
        #   - CVD history only confirmed through secondary care procedure
        #   - uPCR only, converted (female)
        #   - CMS: first cancer code within 5 years

        "patients": {
            "date_of_birth": date(1951, 8, 1),
            "sex": "female",
        },

        "addresses": [
            {
                "start_date": date(2011, 8, 21),
                "end_date": date(2021, 8, 20), # before index
                "imd_rounded": 3000,
                "care_home_is_potential_match": True,
            },
            {
                "start_date": date(2024, 8, 20), # after index
                "end_date": date(2031, 8, 21),
                "imd_rounded": 3000,
                "care_home_is_potential_match": True,
            },
        ],

        "clinical_events": [
            {
                "date": date(2021, 8, 20),
                "snomedct_code": "271649006",       # earlier BP very high
                "numeric_value": 180
            },
            {
                "date": date(2022, 8, 21),
                "snomedct_code": "100171000000100", # more recent BP improbable value
                "numeric_value": 10
            },
            {
                "date": date(2021, 8, 20),
                "snomedct_code": "999791000000106", # hba1c
                "numeric_value": 48
            },
            {
                "date": date(2023, 1, 19),
                "snomedct_code": "1006631000000104", # uPCR only
                "numeric_value": 17.566
            },
            {
                "date": date(2022, 8, 21),
                "ctv3_code": "1377.",               # ex-smoker
            },
            {
                "date": date(2020, 1, 19),
                "snomedct_code": "254837009",       # breast cancer - first code within 5y
            },
            {
                "date": date(2022, 10, 19),
                "snomedct_code": "1000731000000107", # creatinine - exactly 365 days, excluded
                "numeric_value": 150
            },
            {
                "date": date(2022, 10, 20),
                "snomedct_code": "1000731000000107", # creatinine - counted
                "numeric_value": 150
            },
            {
                "date": date(2023, 1, 19),
                "snomedct_code": "1000731000000107", # creatinine - null value
                "numeric_value": None
            },
            {
                "date": date(2023, 2, 18),
                "snomedct_code": "1000731000000107", # creatinine - implausible value
                "numeric_value": 10
            },
            {
                "date": date(2024, 1, 19),
                "snomedct_code": "1000731000000107", # creatinine - after index
                "numeric_value": 150
            },
        ],

        "ethnicity_from_sus": {
            "code": "A"
        },

        "practice_registrations": [
            {
                "start_date": date(2011, 8, 21),
                "end_date": date(2031, 8, 21),
                "practice_nuts1_region_name": None,
            },
        ],

        "apcs": [
            {
                "admission_date": date(2022, 8, 21),
                "all_diagnoses": None,          # ICD-10 (mi / cva / hf)
                "all_procedures": "||K47",      # OPCS-4 (coronary revasc)
            },
        ],

        "medications": [],

        "ons_deaths": {},

        "expected_in_population": True,
        "expected_columns": {
            "basecov_cat_ethnicity": "White",
            "basecov_cat_imd": None,
            "basecov_cat_region": None,
            "basecov_num_uacr": 17.566 / 1.7566,
            "basecov_date_uacr": date(2023, 1, 19),
            "basecov_cat_uacr_category": "A2",
            "basecov_cat_uacr_source": "uPCR",
            "basecov_bin_dm": True,
            "basecov_bin_cvd_history": True,
            "basecov_num_cms": 0.213652 + 1.202615,
        },
    },


    6: {    # index date 2022-05-04
        # tests:
        #   - no snomed or sus ethnicity code - so should be Missing
        #   - two active addresses - most recent start date used
        #   - no active registration at index date
        #   - diabetes drug within the last year
        #   - MI after index only -> no CVD
        #   - uPCR only, converted (male)
        #   - CMS: first cancer code more than 5 years ago, later code ignored

        "patients": {
            "date_of_birth": date(1950, 3, 1),
            "sex": "male",
        },

        "addresses": [
            {
                "start_date": date(2010, 3, 6),
                "end_date": date(2030, 3, 6),
                "imd_rounded": 3000,
                "care_home_is_potential_match": True,
            },
            {
                "start_date": date(2012, 3, 5), # OS prefers the most recent one
                "end_date": None,
                "imd_rounded": 30000,
                "care_home_is_potential_match": False,
            },
        ],

        "clinical_events": [
            {
                "date": date(2023, 3, 6),
                "snomedct_code": "271649006",       # BP after index
                "numeric_value": 150
            },
            {
                "date": date(2022, 3, 6),
                "snomedct_code": "271649006",       # BP in right date range, but null
                "numeric_value": None
            },
            {
                "date": date(2023, 3, 6),
                "snomedct_code": "22298006"         # MI after index
            },
            {
                "date": date(2021, 8, 4),
                "snomedct_code": "1006631000000104", # uPCR only
                "numeric_value": 26.55
            },
            {
                "date": date(2015, 3, 6),
                "ctv3_code": "1372.",               # smoker
            },
            {
                "date": date(2021, 3, 6),
                "ctv3_code": "1371.",               # never smoker - most recent
            },
            {
                "date": date(2016, 3, 5),
                "snomedct_code": "254837009",       # breast cancer - first code > 5y ago
            },
            {
                "date": date(2021, 3, 6),
                "snomedct_code": "254837009",       # breast cancer - later code
            },
        ],

        "ethnicity_from_sus": {},

        "practice_registrations": [
            {
                "start_date": date(2010, 3, 6),
                "end_date": date(2020, 3, 5),
                "practice_nuts1_region_name": "East Midlands",
            },
        ],

        "apcs": [],

        "medications": [
            {
                "date": date(2021, 8, 4),
                "dmd_code": "40033011000001107",    # diabetes drug
            },
        ],

        "ons_deaths": {},

        "expected_in_population": True,
        "expected_columns": {
            "basecov_cat_ethnicity": "Missing",
            "basecov_cat_imd": "5 (least deprived)",
            "basecov_cat_region": None,
            "basecov_num_uacr": 26.55 / 2.655,
            "basecov_date_uacr": date(2021, 8, 4),
            "basecov_cat_uacr_category": "A2",
            "basecov_cat_uacr_source": "uPCR",
            "basecov_bin_dm": True,
            "basecov_bin_cvd_history": False,
            "basecov_num_cms": 0.213652,
        },
    },


    15: {    # index date 2023-09-06
        # tests:
        #   - snomed ethnicity used over sus
        #   - IMD 6600 -> group 2
        #   - most recent uACR out of range so earlier used
        #   - most recent hba1c out of range so earlier 50 used -> diabetes
        #   - CVD via MI in secondary care only
        #   - CMS: anxiety code within the last year

        "patients": {
            "date_of_birth": date(1951, 7, 1),
            "sex": "male",
        },

        "addresses": [
            {
                "start_date": date(2011, 7, 9),
                "end_date": None,
                "imd_rounded": 6600,
                "care_home_is_potential_match": False,
                "care_home_requires_nursing": True,
            },
        ],

        "clinical_events": [
            {
                "date": date(2021, 7, 8),
                "snomedct_code": "40165009"         # Buriats ethnicity - 3
            },
            {
                "date": date(2022, 7, 9),
                "snomedct_code": "271649006",       # BP lower bound
                "numeric_value": 40
            },
            {
                "date": date(2022, 12, 7),
                "snomedct_code": "271649006",       # BP below range
                "numeric_value": 39
            },
            {
                "date": date(2022, 7, 9),
                "snomedct_code": "60621009",        # BMI
                "numeric_value": 24.9
            },
            {
                "date": date(2022, 12, 7),
                "snomedct_code": "60621009",        # BMI out of range
                "numeric_value": 150
            },
            {
                "date": date(2022, 7, 9),
                "snomedct_code": "1023491000000104", # uACR
                "numeric_value": 5
            },
            {
                "date": date(2022, 12, 7),
                "snomedct_code": "1023491000000104", # uACR out of range
                "numeric_value": 3000
            },
            {
                "date": date(2022, 7, 9),
                "ctv3_code": "1371.",               # never smoker
            },
            {
                "date": date(2023, 12, 7),
                "ctv3_code": "1372.",               # smoker - after index
            },
            {
                "date": date(2022, 7, 9),
                "snomedct_code": "999791000000106", # hba1c
                "numeric_value": 50
            },
            {
                "date": date(2022, 12, 7),
                "snomedct_code": "999791000000106", # hba1c out of range
                "numeric_value": 250
            },
            {
                "date": date(2022, 12, 7),
                "snomedct_code": "21897009",        # generalised anxiety disorder
            },
        ],

        "ethnicity_from_sus": {
            "code": "A"
        },

        "practice_registrations": [],

        "apcs": [
            {
                "admission_date": date(2022, 7, 9),
                "all_diagnoses": "I21",         # MI
                "all_procedures": None,
            },
        ],

        "medications": [],

        "ons_deaths": {},

        "expected_in_population": True,
        "expected_columns": {
            "basecov_cat_ethnicity": "Asian",
            "basecov_cat_imd": "2",
            "basecov_num_uacr": 5,
            "basecov_date_uacr": date(2022, 7, 9),
            "basecov_cat_uacr_category": "A2",
            "basecov_cat_uacr_source": "uACR",
            "basecov_bin_dm": True,
            "basecov_bin_cvd_history": True,
            "basecov_num_cms": 0.213652 + 0.324207,
        },
    },


    110: {    # index date 2023-06-10
        # tests:
        #   - uACR after index only -> Missing
        #   - non-T1 diabetes code
        #   - CVD via stroke in primary care
        #   - CMS: anxiety code > 1 year ago and only 3 prescriptions -> no
        #   - CMS: 4 IBS prescriptions in last year -> bowel

        "patients": {
            "date_of_birth": date(1951, 4, 1),
            "sex": "female",
        },

        "clinical_events": [
            {
                "date": date(2022, 4, 12),
                "snomedct_code": "271649006",       # BP upper bound
                "numeric_value": 300
            },
            {
                "date": date(2022, 9, 10),
                "snomedct_code": "271649006",       # BP above range
                "numeric_value": 301
            },
            {
                "date": date(2022, 9, 10),
                "snomedct_code": "60621009",        # BMI
                "numeric_value": 10.0
            },
            {
                "date": date(2023, 9, 10),
                "snomedct_code": "1023491000000104", # uACR after index
                "numeric_value": 50
            },
            {
                "date": date(2016, 4, 11),
                "snomedct_code": "112991000000101", # non-T1 diabetes
            },
            {
                "date": date(2019, 4, 12),
                "snomedct_code": "1078001000000105", # haemorrhagic stroke
            },
            {
                "date": date(2021, 9, 10),
                "snomedct_code": "21897009",        # anxiety - outside last year
            },
        ],

        "medications": [
            {"date": date(2022, 9, 10), "dmd_code": "39704111000001102"},  # sertraline x3
            {"date": date(2022, 12, 11), "dmd_code": "39704111000001102"},
            {"date": date(2023, 3, 12), "dmd_code": "39704111000001102"},
            {"date": date(2022, 7, 11), "dmd_code": "18030911000001104"},  # alverine x4
            {"date": date(2022, 10, 10), "dmd_code": "18030911000001104"},
            {"date": date(2023, 1, 10), "dmd_code": "18030911000001104"},
            {"date": date(2023, 4, 12), "dmd_code": "18030911000001104"},
        ],

        "addresses": [],
        "ethnicity_from_sus": {},
        "practice_registrations": [],
        "apcs": [],
        "ons_deaths": {},

        "expected_in_population": True,
        "expected_columns": {
            "basecov_num_uacr": None,
            "basecov_cat_uacr_category": "Missing",
            "basecov_cat_uacr_source": "Missing",
            "basecov_bin_dm": True,
            "basecov_bin_cvd_history": True,
            "basecov_num_cms": 0.213652 + -0.20368,
        },
    },


    25: {    # index date 2022-05-16
        # tests:
        #   - uACR 3 boundary -> A1
        #   - diabetes drug exactly 365 days before index -> excluded
        #   - CVD via stroke in secondary care
        #   - CMS: 4 constipation prescriptions but one on day 365 -> no
        #   - CMS: 4 antiepileptics for pain, no epilepsy code -> pain

        "patients": {
            "date_of_birth": date(1950, 3, 1),
            "sex": "male",
        },

        "clinical_events": [
            {
                "date": date(2021, 8, 16),
                "snomedct_code": "60621009",        # BMI
                "numeric_value": 18.4
            },
            {
                "date": date(2021, 8, 16),
                "snomedct_code": "1023491000000104", # uACR
                "numeric_value": 3.0
            },
        ],

        "apcs": [
            {
                "admission_date": date(2019, 3, 18),
                "all_diagnoses": "I63",         # cerebral infarction
                "all_procedures": None,
            },
        ],

        "medications": [
            {"date": date(2021, 5, 16), "dmd_code": "40033011000001107"},  # diabetes drug - day 365
            {"date": date(2021, 5, 16), "dmd_code": "3476811000001101"},   # ispaghula x4 - first on day 365
            {"date": date(2021, 8, 16), "dmd_code": "3476811000001101"},
            {"date": date(2021, 11, 16), "dmd_code": "3476811000001101"},
            {"date": date(2022, 2, 15), "dmd_code": "3476811000001101"},
            {"date": date(2021, 8, 16), "dmd_code": "42135711000001109"},  # pregabalin x4
            {"date": date(2021, 10, 16), "dmd_code": "42135711000001109"},
            {"date": date(2021, 12, 16), "dmd_code": "42135711000001109"},
            {"date": date(2022, 2, 15), "dmd_code": "42135711000001109"},
        ],

        "addresses": [],
        "ethnicity_from_sus": {},
        "practice_registrations": [],
        "ons_deaths": {},

        "expected_in_population": True,
        "expected_columns": {
            "basecov_num_uacr": 3.0,
            "basecov_cat_uacr_category": "A1",
            "basecov_bin_dm": False,
            "basecov_bin_cvd_history": True,
            "basecov_num_cms": 0.213652 + 0.445521,
        },
    },


    115: {    # index date 2024-05-10
        # tests:
        #   - uACR 30 boundary -> A2
        #   - diabetes drug 364 days before index -> included
        #   - CVD via HF in primary care (also in CMS HF list)
        #   - CMS: epilepsy code + pregabalin in last year -> epilepsy
        #   - CMS: 4 antiepileptics for pain but has epilepsy code -> no pain

        "patients": {
            "date_of_birth": date(1952, 3, 1),
            "sex": "female",
        },

        "clinical_events": [
            {
                "date": date(2023, 8, 11),
                "snomedct_code": "60621009",        # BMI
                "numeric_value": 18.5
            },
            {
                "date": date(2023, 8, 11),
                "snomedct_code": "1023491000000104", # uACR
                "numeric_value": 30.0
            },
            {
                "date": date(2021, 3, 12),
                "snomedct_code": "10633002",        # acute congestive heart failure
            },
            {
                "date": date(2002, 3, 12),
                "snomedct_code": "84757009",        # epilepsy
            },
        ],

        "medications": [
            {"date": date(2023, 5, 12), "dmd_code": "40033011000001107"},  # diabetes drug - day 364
            {"date": date(2023, 8, 11), "dmd_code": "42135711000001109"},  # pregabalin x4
            {"date": date(2023, 10, 11), "dmd_code": "42135711000001109"},
            {"date": date(2023, 12, 11), "dmd_code": "42135711000001109"},
            {"date": date(2024, 2, 10), "dmd_code": "42135711000001109"},
        ],

        "addresses": [],
        "ethnicity_from_sus": {},
        "practice_registrations": [],
        "apcs": [],
        "ons_deaths": {},

        "expected_in_population": True,
        "expected_columns": {
            "basecov_num_uacr": 30.0,
            "basecov_cat_uacr_category": "A2",
            "basecov_bin_dm": True,
            "basecov_bin_cvd_history": True,
            "basecov_num_cms": 0.213652 + 0.505245 + 0.477465,
        },
    },


    138: {    # index date 2025-06-09
        # tests:
        #   - uACR and uPCR on same day -> uACR used, A3
        #   - most recent hba1c 47 (earlier 60) -> no diabetes
        #   - CVD via HF in secondary care (not in CMS HF)
        #   - CMS: dementia code after ONS death date -> ignored
        #   - CMS: AF code before date of birth -> ignored
        #   - CMS: epilepsy code but prescription > 1 year ago -> no
        #   - CMS: 4 constipation prescriptions in last year -> constipation
        #   - CMS: 4 analgesic prescriptions in last year -> pain
        #   - NB died before index (dummy cohort) - prescriptions before death

        "patients": {
            "date_of_birth": date(1953, 4, 1),
            "sex": "female",
        },

        "ons_deaths": {
            "date": date(2025, 3, 11),
        },

        "clinical_events": [
            {
                "date": date(2024, 9, 9),
                "snomedct_code": "60621009",        # BMI
                "numeric_value": 25.0
            },
            {
                "date": date(2024, 9, 9),
                "snomedct_code": "1023491000000104", # uACR - same day as uPCR
                "numeric_value": 31
            },
            {
                "date": date(2024, 9, 9),
                "snomedct_code": "1006631000000104", # uPCR - same day as uACR
                "numeric_value": 100
            },
            {
                "date": date(2022, 4, 11),
                "snomedct_code": "999791000000106", # hba1c - older
                "numeric_value": 60
            },
            {
                "date": date(2024, 4, 11),
                "snomedct_code": "999791000000106", # hba1c - most recent
                "numeric_value": 47
            },
            {
                "date": date(2025, 4, 11),
                "snomedct_code": "52448006",        # dementia - after death
            },
            {
                "date": date(1943, 4, 11),
                "snomedct_code": "49436004",        # AF - before date of birth
            },
            {
                "date": date(2003, 4, 11),
                "snomedct_code": "84757009",        # epilepsy
            },
        ],

        "apcs": [
            {
                "admission_date": date(2022, 4, 11),
                "all_diagnoses": "I50",         # heart failure
                "all_procedures": None,
            },
        ],

        "medications": [
            {"date": date(2023, 9, 10), "dmd_code": "42137911000001101"},  # valproic acid - > 1 year ago
            {"date": date(2024, 7, 10), "dmd_code": "3476811000001101"},   # ispaghula x4
            {"date": date(2024, 9, 9), "dmd_code": "3476811000001101"},
            {"date": date(2024, 11, 9), "dmd_code": "3476811000001101"},
            {"date": date(2025, 1, 9), "dmd_code": "3476811000001101"},
            {"date": date(2024, 7, 24), "dmd_code": "42009811000001101"}, # co-codamol x4
            {"date": date(2024, 9, 23), "dmd_code": "42009811000001101"},
            {"date": date(2024, 11, 23), "dmd_code": "42009811000001101"},
            {"date": date(2025, 1, 23), "dmd_code": "42009811000001101"},
        ],

        "addresses": [],
        "ethnicity_from_sus": {},
        "practice_registrations": [],

        "expected_in_population": True,
        "expected_columns": {
            "basecov_num_uacr": 31,
            "basecov_cat_uacr_category": "A3",
            "basecov_cat_uacr_source": "uACR",
            "basecov_bin_dm": False,
            "basecov_bin_cvd_history": True,
            "basecov_num_cms": 0.213652 + 0.383006 + 0.445521,
        },
    },


    30: {    # index date 2023-04-24
        # tests:
        #   - two creatinines on the index date -> lowest eGFR used
        #   - implausible creatinine on the index date ignored
        #   - creatinines the day before and after index ignored

        "patients": {
            "date_of_birth": date(1942, 1, 1), # age 81 at index, as in ckd cohort
            "sex": "male",
        },

        "clinical_events": [
            {
                "date": date(2023, 4, 24),
                "snomedct_code": "1000731000000107", # creatinine on index - eGFR 26.2
                "numeric_value": 200
            },
            {
                "date": date(2023, 4, 24),
                "snomedct_code": "1000731000000107", # creatinine on index - eGFR 20.0, lowest
                "numeric_value": 250
            },
            {
                "date": date(2023, 4, 24),
                "snomedct_code": "1000731000000107", # creatinine on index - implausible
                "numeric_value": 3500
            },
            {
                "date": date(2023, 4, 23),
                "snomedct_code": "1000731000000107", # creatinine day before index
                "numeric_value": 400
            },
            {
                "date": date(2023, 4, 25),
                "snomedct_code": "1000731000000107", # creatinine day after index
                "numeric_value": 400
            },
        ],

        "addresses": [],
        "ethnicity_from_sus": {},
        "practice_registrations": [],
        "apcs": [],
        "medications": [],
        "ons_deaths": {},

        "expected_in_population": True,
        "expected_columns": {
            "basecov_num_age": 81,
            "basecov_cat_sex": "male",
            "basecov_num_egfr_index": 20.007953490844418,
        },
    },

}
