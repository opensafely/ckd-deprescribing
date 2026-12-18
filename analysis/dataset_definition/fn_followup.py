#####################################################################
# This script provides the logic to exatrct teh followup variables 
# for the cohort for censoring:
# - death dates
# - deregistration dates
# - KRT initiation dates
#####################################################################

from ehrql import case, days, when
from ehrql.tables.tpp import (
    clinical_events,
    ons_deaths,
    patients,
    practice_registrations,
)

from codelists import (
    primary_care_dialysis_codes,
    primary_care_krt_codes,
    primary_care_ktx_codes,
)


def add_followup_columns(dataset, index_date):

    # KRT
    first_krt_after_index = (
        clinical_events
        .where(clinical_events.snomedct_code.is_in(primary_care_krt_codes))
        .where(clinical_events.date.is_after(index_date))
        .sort_by(clinical_events.date)
        .first_for_patient()
    )

    primary_care_krt_type = case(
        when(
            first_krt_after_index.snomedct_code.is_in(primary_care_dialysis_codes)
        ).then("dialysis"),
        when(
            first_krt_after_index.snomedct_code.is_in(primary_care_ktx_codes)
        ).then("transplant"),
        otherwise=None,
    )

    # Deregistration
    reg1 = practice_registrations.for_patient_on(index_date)

    reg2 = ( # reg2 - registration that overlaps or immediately continues from reg1?
        practice_registrations
        .where(
            practice_registrations.start_date.is_on_or_before(reg1.end_date + days(1)) &
            (
                practice_registrations.end_date.is_null() |
                practice_registrations.end_date.is_after(reg1.end_date)
            )
        )
        .sort_by(practice_registrations.start_date)
        .last_for_patient()
    )

    reg3 = ( # reg3 - same as above but for reg 2
        practice_registrations
        .where(
            practice_registrations.start_date.is_on_or_before(reg2.end_date + days(1)) &
            (
                practice_registrations.end_date.is_null() |
                practice_registrations.end_date.is_after(reg2.end_date)
            )
        )
        .sort_by(practice_registrations.start_date)
        .last_for_patient()
    )

    # Define the columns
    columns = {
        "fu_date_index": index_date,
        "fu_date_death_gp": patients.date_of_death,
        "fu_date_death_ons": ons_deaths.date,
        "fu_date_krt": first_krt_after_index.date,
        "fu_cat_krt_type": primary_care_krt_type,
        "fu_date_reg1_end": reg1.end_date,
        "fu_date_reg2_start": reg2.start_date,
        "fu_date_reg2_end": reg2.end_date,
        "fu_date_reg3_start": reg3.start_date,
        "fu_date_reg3_end": reg3.end_date,
    }

    # Add the columns to the dataset
    for name, expr in columns.items():
        dataset.add_column(name, expr)