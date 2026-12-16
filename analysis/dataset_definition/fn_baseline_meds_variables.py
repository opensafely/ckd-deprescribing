##########################################################################
# This script writes functions to extract medication-related variables
##########################################################################

from ehrql import days
from ehrql.tables.tpp import medications
from variable_helper_functions import matching_med_dmd_between

from codelists import bnf_chapter_dmd_codes

####################################################################################
# add_recent_prescriptions
# ##################################################################################
# This function returns prescriptions on or before the index date 
# It looks in windows of length window_days backward from the index date, and 
# pulls med_slots worth of medicines. It then iterates n_windows times.
# Windows keep each med_slots low to prevent memory issues in the backend

# Output columns are med_dmd_code_1, med_date_1, med_dmd_code_2, med_date_2, etc.
# med_dmd_code_1 is the most recent prescription and slots are numbered across
# windows.

# Same-day prescriptions are ordered lexicographically by dmd_code string
# (not numerically). Rows with identical date and dmd_code are treated as duplicates 
# and collapsed to one entry.
####################################################################################

def add_recent_prescriptions(index_date, med_slots=20, window_days=7, n_windows=26):

    output = {}

    for i in range(n_windows):
        
        window_end = index_date - days(i * window_days) # window 0 ends on the index date, window 1 the week before, etc.
        window_start = window_end - days(window_days - 1)

        remaining = medications.where(
            medications.date.is_on_or_before(window_end) &
            medications.date.is_on_or_after(window_start)
        ).sort_by(
            medications.date,
            medications.dmd_code,
        )

        for j in range(1, med_slots + 1):

            current = remaining.last_for_patient() # most recent still remaining
            current_date = current.date
            current_code = current.dmd_code

            # store the current dates and codes in the output
            slot = i * med_slots + j
            output[f"med_dmd_code_{slot}"] = current_code
            output[f"med_date_{slot}"] = current_date

            # remaining = remaining prescriptions
            remaining = remaining.where(
                medications.date.is_before(current_date) |
                (
                    (medications.date == current_date) &
                    (medications.dmd_code != current_code)
                )
            )

    return output


#############################################################################
# add_prescription_columns
#############################################################################
# this simply adds the columns defined in add_recent_prescriptions() to the
# dataset.
#############################################################################

def add_prescription_columns(dataset, index_date, med_slots=20, window_days=7, n_windows=26):

    for name, expr in add_recent_prescriptions(
        index_date,
        med_slots=med_slots,
        window_days=window_days,
        n_windows=n_windows
        ).items():
        dataset.add_column(name, expr)


#############################################################################
# add_med_count_columns
#############################################################################
# This function counts prescriptions for each BNF chapter in the lookback
# windows (7, 14, 30, 60, 90, 180 days) prior to the index. This is a screening 
# function to know how best to run later extraction.
# It outputs two types of counts:
# - _all_ = count of rows of the medication table
# - _distdmd_ = count of distinct dmd codes in medication table
#############################################################################

def add_med_count_columns(dataset, index_date):

    columns = {}

    for chapter, codelist in bnf_chapter_dmd_codes.items():
        for lookback_window in [7, 14, 30, 60, 90, 180]:
            med_events = matching_med_dmd_between(codelist, index_date - days(lookback_window - 1), index_date)
            columns[f"med_num_all_{chapter}_{lookback_window}"] = med_events.count_for_patient()
            columns[f"med_num_distdmd_{chapter}_{lookback_window}"] = med_events.dmd_code.count_distinct_for_patient()
            # distbnf_ = count of distinct bnf_substances (mapped from dmd_codes) with to_category. This was memory 
            # intensive so dropping for now.
            # if lookback_window in [90, 180]:
            #     med_substances = med_events.dmd_code.to_category(bnf_chapter_dmd_to_bnf[chapter])
            #     columns[f"med_num_distbnf_{chapter}_{lookback_window}"] = med_substances.count_distinct_for_patient()

    columns["med_num_all_any_180"] = medications.where(
        medications.date.is_on_or_between(index_date - days(179), index_date)
    ).count_for_patient()

    for name, expr in columns.items():
        dataset.add_column(name, expr)


#############################################################################
# add_distinct_dmd_columns
#############################################################################
# Per BNF chapter, this finds each distinct dmd code prescribed in the 90
# days prior to the index date up to n_slots. For each it also gives the 
# number of distinct dates and the first and last dates in the 180 days up 
# to the index date - this is to allow chronic definitions to be applied.
#
# med_num_distdmd_90 is added so truncation (> n_slots) can be checked in R.
#############################################################################

def add_distinct_dmd_columns(dataset, index_date, chapter, n_slots):

    codelist = bnf_chapter_dmd_codes[chapter]
    meds_90 = matching_med_dmd_between(codelist, index_date - days(89), index_date)
    meds_180 = matching_med_dmd_between(codelist, index_date - days(179), index_date)

    dataset.add_column(f"med{chapter}_num_distdmd_90", meds_90.dmd_code.count_distinct_for_patient())

    remaining = meds_90.sort_by(meds_90.date, meds_90.dmd_code)

    for k in range(1, n_slots + 1):
        code = remaining.last_for_patient().dmd_code
        code_180 = meds_180.where(meds_180.dmd_code == code)

        dataset.add_column(f"med{chapter}_dmd_code_{k}", code)
        dataset.add_column(f"med{chapter}_num_distdates_{k}", code_180.date.count_distinct_for_patient())
        dataset.add_column(f"med{chapter}_date_first_{k}", code_180.date.minimum_for_patient())
        dataset.add_column(f"med{chapter}_date_last_{k}", code_180.date.maximum_for_patient())
        
        remaining = remaining.where(remaining.dmd_code != code)
