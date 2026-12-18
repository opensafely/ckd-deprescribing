###############################################################################
# This script defines baseline covariates that are common to all analyses.
# 
# add_basecov_columns() is the function to pull all 
# the variables into a list to add to the dataset

# See protocols/protocol.md for full list of included covariates
###############################################################################

from ehrql import case, days, minimum_of, when
from ehrql.tables.tpp import (
    addresses,
    clinical_events,
    ons_deaths,
    patients,
    practice_registrations,
)
from fn_cambridgemultimorbidityscore import get_cms_on_date
from variable_helper_functions import (
    creatinine_events_before,
    egfr_ckdepi2009,
    ever_matching_event_apcs_icd10_before,
    ever_matching_event_clinical_ctv3_before,
    ever_matching_event_clinical_snomed_before,
    ever_matching_procedure_apcs_opcs4_before,
    filter_codes_by_category,
    get_imd,
    get_latest_ethnicity,
    last_matching_event_clinical_ctv3_before,
    last_matching_event_clinical_snomed_before,
    matching_med_dmd_between,
)

from codelists import *


def add_basecov_columns(dataset, index_date, age, sex):
        
    ##############################################################################
    # Age
    ##############################################################################
    # pulled through with table_from_file age as integer, in whole elapsed calendar years


    ############################################################################## 
    # Sex
    ##############################################################################
    # pulled through with table_from_file male/female only as string


    ##############################################################################
    # Ethnicity
    ##############################################################################
    # get_latest_ethnicity() is defined in variable_helper_functions.py: checks
    # clinical_events for ethnicity SNOMED codes, falls back to ethnicity_from_sus
    # and returns a 6- or 16-category breakdown.


    ############################################################################## 
    # eGFR
    ##############################################################################
    # Recomputed from creatinine on the index date
    # Lowest value if more than one on the same day
    scr_on_index = creatinine_events_before(index_date).where( # helper uses .is_on_or_before
        clinical_events.date == index_date
    )
    egfr_index = egfr_ckdepi2009(
        scr_on_index.numeric_value,
        patients.age_on(scr_on_index.date),
        patients.sex
    ).minimum_for_patient()


    ##############################################################################
    # Number of chronic prescriptions
    ##############################################################################
    # Defined in dataset_baseline_meds_analysed - combined elsewhere


    ##############################################################################
    # IMD
    ##############################################################################
    # get_imd() is defined in variable_helper_functions.py: buckets
    # addresses.imd_rounded at index_date into n equal-sized groups (1 = most
    # deprived) and returns an ordinal label.


    ##############################################################################
    # Region
    ##############################################################################
    # NUTS1 region of the patient's registered practice at index_date
    region = (
        practice_registrations
        .for_patient_on(index_date)
        .practice_nuts1_region_name
    )

    ##############################################################################
    # Factors associated with underserved communities
    # definitions follow opensafely/reduce-wp2 underserved.py
    ##############################################################################
    # Derived from the addresses table rather than a codelist. Uses TPP's 
    # potential care-home match flag at index_date.
    care_home = case(
        when(
            addresses.for_patient_on(index_date).care_home_is_potential_match |
            addresses.for_patient_on(index_date).care_home_requires_nursing |
            addresses.for_patient_on(index_date).care_home_does_not_require_nursing
        ).then(True),
        otherwise=False,
    )

    last_year = clinical_events.date.is_on_or_after(index_date - days(364))

    # Homelessness within the last year
    homeless = ever_matching_event_clinical_snomed_before(
        homeless_codes_snomed, index_date, where=last_year
    ).exists_for_patient()

    # Housebound within the last year - without not housebound afterwards
    housebound_date = last_matching_event_clinical_snomed_before(
        housebound_codes_snomed, index_date, where=last_year
    ).date
    not_housebound_date = last_matching_event_clinical_snomed_before(
        not_housebound_codes_snomed, index_date, where=last_year
    ).date
    housebound = housebound_date.is_not_null() & (
        housebound_date.is_after(not_housebound_date) | not_housebound_date.is_null()
    )

    ##############################################################################
    # Clinical values (most recent on or before index)
    ##############################################################################
    # BP - not currently in use
    most_recent_sbp = last_matching_event_clinical_snomed_before(
        sbp_codes, 
        index_date, 
        where = (
            (clinical_events.numeric_value >= 40)
            & (clinical_events.numeric_value <= 300)
        )
    )

    # BMI - not currently in use
    bmi_measurement = last_matching_event_clinical_snomed_before(
        bmi_value_codes_snomed,
        index_date,
        where = (
            (clinical_events.numeric_value >= 10)
            & (clinical_events.numeric_value <= 100)
        )
    )

    bmi_value = bmi_measurement.numeric_value

    bmi_grouping = case(
        when(bmi_value < 18.5).then("Underweight (<18.5)"),
        when((bmi_value >= 18.5) & (bmi_value < 25)).then("Healthy weight (18.5-24.9)"),
        when((bmi_value >= 25.0) & (bmi_value < 30)).then("Overweight (25-29.9)"),
        when(bmi_value >= 30.0).then("Obese (>=30)"),
        otherwise = "Missing" 
    )

    ##############################################################################
    # COMORBIDITIES
    ##############################################################################
    # Multimorbidity score
    death_date = minimum_of(patients.date_of_death, ons_deaths.date)
    cms_parts = get_cms_on_date(index_date, death_date, return_components=True)
    cms_score = cms_parts.pop("cms") # remove and return the score from the dict

    # History of CV disease: previous MI, coronary revascularisation, heart 
    # failure, stroke ----------------------------------------------------- 

    # Previous MI or coronary revascularisation
    mi_or_coronary_revasc = (
        ever_matching_event_clinical_snomed_before(mi_codes_snomed, index_date).exists_for_patient()
        | ever_matching_event_apcs_icd10_before(mi_codes_icd10, index_date).exists_for_patient()
        | ever_matching_procedure_apcs_opcs4_before(coronary_revasc_codes_opcs4, index_date).exists_for_patient()
    )

    # Previous stroke
    prior_cva = (
        ever_matching_event_clinical_snomed_before(cva_codes_snomed, index_date).exists_for_patient()
        | ever_matching_event_apcs_icd10_before(cva_codes_icd10, index_date).exists_for_patient()
    )

    # Previous HF diagnosis
    prior_hf = (
        ever_matching_event_clinical_snomed_before(hf_codes_snomed, index_date).exists_for_patient()
        | ever_matching_event_apcs_icd10_before(hf_codes_icd10, index_date).exists_for_patient()
    )

    cvd_history = mi_or_coronary_revasc | prior_cva | prior_hf

    # Diabetes

    # https://www.kidney-international.org/article/S0085-2538(18)30097-8/fulltext
    # CKD PC defined diabetes in various ways depending on which cohort used:
    # - fasting glucose ≥7.0 mmol/l (126 mg/dl),
    # - nonfasting glucose ≥11.1 mmol/l (200 mg/dl),
    # - hemoglobin A1c ≥6.5%, 
    # - use of glucose-lowering drugs,
    # - or self-reported diabetes

    # For our study decided against using OpenSAFELY diabetes-algo action as
    # distinction between different types of diabetes not required
    # https://actions.opensafely.org/actions/diabetes-algo/v0.0.13/

    # Operationalised here with snomed/icd10 codes, meds and hba1c:

    t1dm_diagnosis = ever_matching_event_clinical_snomed_before(dm1_codes_snomed, index_date).exists_for_patient()

    other_dm_diagnosis = ever_matching_event_clinical_snomed_before(dm_not1_codes_snomed, index_date).exists_for_patient()

    recent_hba1c = last_matching_event_clinical_snomed_before(
        hba1c_codes_snomed, 
        index_date, 
        where = (
            (clinical_events.numeric_value >= 15)
            & (clinical_events.numeric_value <= 200)
        )
    ).numeric_value

    diabetes_drugs = matching_med_dmd_between(dm_drug_codes_dmd, index_date - days(364), index_date).exists_for_patient()

    diabetes = case(
        when(
            t1dm_diagnosis | other_dm_diagnosis | diabetes_drugs | (recent_hba1c >= 48)
        ).then(True),
        otherwise=False,
    )
    
    # Other comorbidities not in use

    # liver_disease = (
    #     ever_matching_event_clinical_snomed_before(liver_disease_codes_snomed, index_date).exists_for_patient()
    #     | ever_matching_event_apcs_icd10_before(liver_disease_codes_icd10, index_date).exists_for_patient()
    # )
    # cancer = (
    #     ever_matching_event_clinical_snomed_before(cancer_codes_snomed, index_date).exists_for_patient()
    #     | ever_matching_event_apcs_icd10_before(cancer_codes_icd10, index_date).exists_for_patient()
    # )
    # dementia = (
    #     ever_matching_event_clinical_snomed_before(dementia_codes_snomed, index_date).exists_for_patient()
    #     | ever_matching_event_apcs_icd10_before(dementia_codes_icd10, index_date).exists_for_patient()
    # )
    # copd = (
    #     ever_matching_event_clinical_snomed_before(copd_codes_snomed, index_date).exists_for_patient()
    #     | ever_matching_event_apcs_icd10_before(copd_codes_icd10, index_date).exists_for_patient()
    # )

    # # Cardiac procedures (join the CV history above)
    # pacemaker = (
    #     ever_matching_event_clinical_snomed_before(pacemaker_codes_snomed, index_date).exists_for_patient()
    #     | ever_matching_procedure_apcs_opcs4_before(pacemaker_codes_opcs4, index_date).exists_for_patient()
    # )
    # cardiac_ablation = (
    #     ever_matching_event_clinical_snomed_before(cardiac_ablation_codes_snomed, index_date).exists_for_patient()
    #     | ever_matching_procedure_apcs_opcs4_before(cardiac_ablation_codes_opcs4, index_date).exists_for_patient()
    # )


    ##############################################################################
    # Urinary protein/albumin excretion
    ##############################################################################
    # Most recent uACR and uPCR values before index. The uPCR->uACR conversion
    # (divide by 2.655 for men and 1.7566 for women, applied to mg/g or mg/mmol)
    # - numbers obtained from CKDPC risk calculator paper - appendix S1
    # https://www.kidney-international.org/article/S0085-2538(18)30097-8/fulltext

    most_recent_uacr = last_matching_event_clinical_snomed_before(
        uacr_codes_snomed, 
        index_date, 
        where = (
            (clinical_events.numeric_value >= 0)
            & (clinical_events.numeric_value <= 2500)
        )
    )

    most_recent_upcr = last_matching_event_clinical_snomed_before(
        upcr_codes_snomed, 
        index_date, 
        where = (
            (clinical_events.numeric_value >= 0)
            & (clinical_events.numeric_value <= 2500)
        )
    )

    conversion_factor = case(
        when(patients.sex == "male").then(2.655),
        when(patients.sex == "female").then(1.7566)
    )

    # Define whichever proteinuria measurement is more recent
    uacr_source = case(
        when(
            most_recent_uacr.exists_for_patient()
            & (
                ~most_recent_upcr.exists_for_patient()
                | most_recent_uacr.date.is_on_or_after(most_recent_upcr.date)
            )
        ).then("uACR"),
        when(most_recent_upcr.exists_for_patient()).then("uPCR"),
        otherwise="Missing"
    )

    # And then convert uPCR values to uACR if required
    uacr_value = case(
        when(uacr_source == "uACR").then(most_recent_uacr.numeric_value),
        when(uacr_source == "uPCR").then(most_recent_upcr.numeric_value / conversion_factor)
    )

    uacr_date = case(
        when(uacr_source == "uACR").then(most_recent_uacr.date),
        when(uacr_source == "uPCR").then(most_recent_upcr.date)
    )

    # Then map to KDIGO albuminuria categories
    # Officially A1 is <3, but coded as <=3 here because in clinical_events table
    # patient values of <3 will display as 3 - relational operator is not exposed
    uacr_category = case(
        when(uacr_value <= 3).then("A1"),
        when((uacr_value > 3) & (uacr_value <= 30)).then("A2"),
        when(uacr_value > 30).then("A3"),
        otherwise="Missing",
    )

    ##############################################################################
    # Smoking status - not currently in use
    ##############################################################################
    # Most recent smoking status before index, mapped to:
    # S (smoker), E (ex-smoker), N (never-smoker), M (missing)
    most_recent_smoking_cat = (
        last_matching_event_clinical_ctv3_before(smoking_clear, index_date)
        .ctv3_code.to_category(smoking_clear)
    )
    ever_smoked = ever_matching_event_clinical_ctv3_before(
        (filter_codes_by_category(smoking_clear, include=["S", "E"])), index_date
        ).exists_for_patient()

    smoking_status = case(
        when(most_recent_smoking_cat == "S").then("S"),
        when((most_recent_smoking_cat == "E") | ((most_recent_smoking_cat == "N") & (ever_smoked == True))).then("E"),
        when((most_recent_smoking_cat == "N") & (ever_smoked == False)).then("N"),
        otherwise="M"
    )

    # ##############################################################################
    # # Frailty- not currently in use
    # ##############################################################################
    # # Electronic Frailty Index (eFI) is a composite of 36 deficit domains. Waiting
    # # on code


    # ##############################################################################
    # # Clinical events + processes e.g. falls/hospitalisations - none currently in use
    # ##############################################################################
    # # Falls in primary (SNOMED) or secondary (ICD-10) care
    # prior_falls = (
    #     ever_matching_event_clinical_snomed_before(falls_codes_snomed, index_date).exists_for_patient()
    #     | ever_matching_event_apcs_icd10_before(falls_codes_icd10, index_date).exists_for_patient()
    # )

    # # Most recent inpatient discharge date before index. The relevant look-back
    # # window is a design choice and is applied later in the R processing stage.
    # last_hosp_discharge_date = (
    #     apcs
    #     .where(apcs.discharge_date.is_on_or_before(index_date))
    #     .sort_by(apcs.discharge_date)
    #     .last_for_patient()
    #     .discharge_date
    # )

    # # Structured medication review ever before index
    # structured_med_review = ever_matching_event_clinical_snomed_before(
    #     structured_med_review_codes_snomed, index_date
    # ).exists_for_patient()

    # # Most recent move to a care facility before index
    # care_facility_move_date = last_matching_event_clinical_snomed_before(
    #     care_facility_move_codes_snomed, index_date
    # ).date

    # Number of kidney function checks in the past year
    # Multiple tests on same date count once
    n_creatinine_tests = (
        clinical_events
        .where(clinical_events.snomedct_code.is_in(creatinine_codes))
        .where(clinical_events.date.is_on_or_between(index_date - days(364), index_date))
        .where(
            (clinical_events.numeric_value >= 20)
            & (clinical_events.numeric_value <= 3000)
        )
        .date
        .count_distinct_for_patient()
    )

    #########################################################################
    # COMBINE ALL COVARIATE VARIABLES INTO ONE FUNCTION
    #########################################################################

    columns = {
        # pulled through with table_from_file
        "basecov_num_age": age,
        "basecov_cat_sex": sex,
        "basecov_date_index": index_date,

        # demographics
        "basecov_cat_ethnicity": get_latest_ethnicity(index_date, ethnicity_codes, grouping=6),
        "basecov_cat_imd": get_imd(index_date, groups=5, max_imd=32844),
        "basecov_cat_region": region,
        "basecov_cat_smoker_status": smoking_status,

        # Underserved communities
        "basecov_bin_care_home": care_home,
        "basecov_bin_migrant": ever_matching_event_clinical_snomed_before(migrant_codes_snomed, index_date).exists_for_patient(),
        "basecov_bin_non_english": ever_matching_event_clinical_snomed_before(non_english_codes_snomed, index_date).exists_for_patient(),
        "basecov_bin_homeless": homeless,
        "basecov_bin_housebound": housebound,

        # clinical values
        "basecov_num_uacr": uacr_value,
        "basecov_date_uacr": uacr_date,
        "basecov_cat_uacr_category": uacr_category,
        "basecov_cat_uacr_source": uacr_source,
        "basecov_num_egfr_index": egfr_index,

        # comorbidities
        "basecov_bin_dm": diabetes,
        "basecov_bin_cvd_history": cvd_history,
        "basecov_num_cms": cms_score
    }

    # add tje CMS components to the columns dict
    columns.update({
        f"basecov_bin_cms_{name}": value
        for name, value in cms_parts.items()
    })

    for name, expr in columns.items():
        dataset.add_column(name, expr)



