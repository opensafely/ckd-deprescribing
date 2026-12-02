# Patterns of Prescribing and Medication Discontinuation for People in England who Develop Chronic Kidney Disease Stages G3a to G5: An OpenSAFELY Study Protocol
Matthew Letts<sup>1,2</sup>, Robert Porteous<sup>1</sup>, Rachel
Denholm<sup>1</sup>, Rupert Payne<sup>3</sup>, Jonathan
Sterne<sup>1</sup>, Fergus Caskey<sup>2</sup>

<sup>1</sup> Electronic Health Records Group, Population Health
Sciences, Bristol Medical School, University of Bristol, Bristol, UK

<sup>2</sup> Bristol Renal, Population Health Sciences, Bristol Medical
School, University of Bristol, Bristol, UK

<sup>3</sup> Exeter Collaboration for Academic Primary Care, University
of Exeter, Exeter, UK

------------------------------------------------------------------------

Version date: 2nd December 2026. Git version control visible on
[Github](https://github.com/opensafely/ckd-deprescribing/tree/main/protocols)

------------------------------------------------------------------------

# Background

Ninety-six percent of people living with chronic kidney disease (CKD)
stages 3a, 3b, 4 and 5 live with multiple long-term conditions (1). As a
result, polypharmacy is highly prevalent. In particular, people with CKD
stages 4 and 5 are prescribed on average 8-9 medicines per day (and
\>100 pills per week) (2). Polypharmacy is well linked to avoidable
harms such as falls and hospitalisations (3) so its improved management
is a key aim for multiple current policy initiatives (4,5). Indeed, the
World Health Organisation’s active global patient safety challenge is to
achieve *Medication Without Harm* (5). For people with CKD, the risk of
medication-related harm is particularly high, as unpredictable drug
handling and excretion can lead to accumulation and toxicity (6), making
people living with CKD a high priority group to study (7). Additionally,
many clinical trials that have established the safety and effectiveness
of common medicines have excluded people living with CKD, and often the
trial populations do not reflect the comorbidity and diversity of this
group. This means clinicians are commonly prescribing based on limited
evidence (8).

Deprescribing - the systematic process of stopping or reducing
medicines - is a proposed way of reducing the harms associated with
polypharmacy. There is good evidence that deprescribing is generally
acceptable to clinicians and patients (9), and can reduce potentially
inappropriate prescribing (10). However, whether this translates to a
reduction in harm is unclear (10), and there are currently few
evidence-based guidelines that include deprescribing recommendations
(11). Within the recent KDIGO (Kidney Disease \| Improving Global
Outcomes) international CKD management guideline update there is a new
chapter entitled *Medication management and Drug Stewardship*, in which
the authors discuss the extent of polypharmacy in people with kidney
disease, whilst also acknowledging that evidence to guide its management
is limited (12). For people living with CKD, there is little knowledge
of how much deprescribing occurs, and research into the effects of
deprescribing on clinically-relevant outcomes is needed.

The importance and value of harnessing routinely collected healthcare
data for research purposes is increasingly recognised (13). These data,
collected as individuals interact with healthcare services, provide key
information about real-world practice patterns and effects of
interventions at scale. In routine healthcare data, it is difficult to
define true deprescribing. Medication discontinuation is therefore
commonly used as a proxy, although the reasoning for discontinuation is
not known.

In this study we will characterise the patterns of prescribing at the
population-level in England for people as they develop CKD of varying
stages (G3a, G3b, G4, G5). This is often a clinical trigger for
medication change (12), so we will then describe the subsequent patterns
of discontinuation of a select group of medicine classes over the
following 2 years. This descriptive study will inform future planned
work aiming to use routine data to estimate the causal effects of
medication discontinuation in this population.

# Objectives

1.  To describe the numbers and types of chronic prescriptions people
    are in receipt of when they first reach CKD stages G3a, G3b, G4, and
    G5.
2.  To describe patterns of discontinuation of certain chronically
    prescribed medicines in the 2 years after reaching each stage of
    CKD.
3.  *Exploratory:* To identify the clinical and sociodemographic factors
    associated with discontinuation of statins and proton pump
    inhibitors.

# Methods

## Summary of design

We will conduct a retrospective cohort study using English linked
primary care records. Individuals will enter a separate cohort for each
CKD stage (G3a, G3b, G4, G5) that they reach. Baseline prescribing will
be analysed cross-sectionally at entry to each cohort. Then medication
discontinuation over the subsequent 2 years will be studied.

## Data sources

We will analyse the primary care record data of people living in England
that is stored and managed by The Phoenix Partnership (TPP),
specifically through the OpenSAFELY-TPP secure analytical platform. We
will utilise OpenSAFELY-TPP’s established linkages to:

- Office for National Statistics (ONS) data on registered deaths
- NHS Secondary Uses Service data, which includes information regarding
  hospital admissions, and is used to derive each individual’s ethnicity
- Data on Index of Multiple Deprivation (IMD)

## Study population

### Summary

Individuals will enter the study population on the date(s) that they
reach CKD stages G3a, G3b, G4, or G5 (the **index date(s)**) between 1st
January 2011 and 31st December 2023 (the **study window**). Each person
may contribute to more than one CKD stage cohort if their CKD progresses
over this time. Prescribing will be followed up for 2 years subsequent
to each index date to assess for medication discontinuation. The last
possible date of follow-up is therefore 31st December 2025 (the **study
end date**).

### Defining chronic kidney disease

Kidney function as measured by estimated glomerular filtration rate
(eGFR) will be calculated from each person’s serum creatinine
measurements using the 2009 CKD-EPI equation without the ethnicity
coefficient (as recommended by the [UK Kidney
Association](https://www.ukkidney.org/health-professionals/information-resources/uk-eckd-guide/measurement-kidney-function)).
Implausible creatinine values (outside of 20-3000 µmol/L) will be
ignored.

CKD stages are defined by the following eGFR ranges (12):

- CKD stage G3a = eGFR 45-59 ml/min/1.73m<sup>2</sup>
- CKD stage G3b = eGFR 30-44 ml/min/1.73m<sup>2</sup>
- CKD stage G4 = eGFR 15-29 ml/min/1.73m<sup>2</sup>
- CKD stage G5 = eGFR \<15 ml/min/1.73m<sup>2</sup>

SNOMED codes for CKD will not be used to define cohort entry, but will
rather be explored to check the alignment between coded-CKD and
eGFR-defined CKD.

### Cohort entry (index date)

Entry to each CKD stage cohort is defined by the presence of eGFR
measurements below that stage’s upper eGFR limit (G3a \<60, G3b \<45, G4
\<30, G5 \<15). Any eGFR measurements within a person’s record will be
used, so long as they are dated after the person’s date of birth. Where
multiple are recorded on the same day, the lowest is used.

The index date is the date of eGFR 2 in the first pair of measurements
(eGFR 1, eGFR 2) where:

- Both are below the upper limit for that stage
- eGFR 2 is at least 90 days after eGFR 1
- No measurement at or above the upper limit for that stage lies between
  them (if an intervening higher measurement is found, eGFR 1 becomes
  the first value below the upper limit for that stage after this)

To ensure that any given stage is newly reached, there must also be an
eGFR measurement prior to eGFR 1 which is at or above the upper limit
(eGFR 0). To ensure that no intervening measurements are missed, eGFR 0,
eGFR 1 and eGFR 2 must all fall within a single registration period.

The index date is the first time ever that these criteria are met; if
this falls outside of the study window the person is not included in
that cohort. It is possible for individuals to enter more than one
cohort on the same date if their kidney function is infrequently
measured or decreases quickly.

The criteria for entry into each cohort are identical apart from the
eGFR limit. The decision process is shown in
<a href="#fig-entry" class="quarto-xref">Figure 1</a> and worked
examples are given in
<a href="#fig-examples" class="quarto-xref">Figure 2</a>.

<div id="fig-entry">

![](../docs/figures/ckd-cohort-logic.drawio.svg)

Figure 1: Logic applied for entry to a CKD stage cohort, using CKD G4 as
an example. K is the maximum number of restarts allowed by the code

</div>

<div id="fig-examples">

![](../docs/figures/cohort-inclusion-diagram.drawio.svg)

Figure 2: Example patients showing entry to and follow-up within each
CKD stage cohort, applying the entry criteria described above

</div>

### Inclusion criteria

On each index date individuals must also meet all the following criteria
to be included:

- Alive
- Aged ≥18 and ≤110 years
- Continuous registration at a single GP practice that uses TPP software
  for at least 12 months prior.
- Known sex that is exactly ‘male’ or ‘female’

### Exclusion criteria

People who have received kidney replacement therapy (KRT) of any form on
or before an index date will be excluded. KRT will be defined as a
primary care SNOMED code indicating receipt of dialysis or transplant
ever. This method has been shown to be sensitive for identifying the
prevalent KRT population in England (14). Secondary care KRT codes will
not be used, as they are more likely to capture acute dialysis in people
who then recover. Any such people with a primary care KRT code will
still be excluded, as they cannot be reliably distinguished from people
receiving chronic KRT.

### Follow up

Study participants will be followed up from the index date until the
earliest of:

- End of maximum follow up period (2 years)
- Death
- Initiation of kidney replacement therapy (as defined above)
- End of registration with GP practice that uses TPP software

Follow up is not stopped if someone progresses to a more advanced CKD
stage. They continue follow up in their current cohort and enter a new
one.

### Data quality assurance criteria

We will remove patients with missing or impossible dates of birth or
death as these indicate poor data quality:

- Year of birth is missing
- Year of birth is after year of death
- Date of death is after today (the date the analysis is executed)
- Year of birth is after today (the date the analysis is executed)

## Prescribing information

### Prescribing data

In this analysis we will study chronic prescribing on each index date
and the trends of medication discontinuation over the following 2 years.

The medication table within OpenSAFELY-TPP contains information for
every medication that is prescribed in primary care. Each prescription
is recorded using its corresponding NHS dictionary of medicines and
devices (dm+d) code and corresponding date. [dm+d
codes](https://digital.nhs.uk/data-and-information/information-standards/governance/latest-activity/standards-and-collections/scci0052-dictionary-of-medicines-and-devices-dm-d/)
are the preferred mechanism through which medicinal product
identification and communication occurs within the NHS. In OpenSAFELY,
each dm+d code corresponds to the name (e.g. atorvastatin), strength
(e.g. 40mg) and formulation (e.g. tablet) of a prescribed drug. Data on
the dosing recommendation (e.g. take 1 tablet once a day), the quantity
of a medication prescribed (e.g. 28 tablets), whether a prescription was
dispensed, or whether the patient adhered to the medication as
prescribed are not available.

### Prescribing data handling

Prescriptions will be identified using dm+d codelists converted from BNF
chapters 1–4 and 6–10 on OpenCodelists, which include historical codes
that have since been replaced. These chapters, mirroring those used by
the [NHSBSA medicines
optimisation](https://www.nhsbsa.nhs.uk/access-our-data-products/epact2/dashboards-and-specifications/medicines-optimisation-polypharmacy)
dashboards, include the medicines that are most likely to be used long
term.

Each dm+d code will be assigned its BNF substance code (the first 9
characters of its BNF code), and substances will be grouped into
clinically meaningful classes. Analyses will be restricted to oral
medicines, defined as dm+d codes with an oral licensed route in the [NHS
TRUD](https://isd.digital.nhs.uk/trud/users/guest/filters/0/categories/6)
dm+d reference files.

### Medication inclusion / exclusion criteria

Medicines will be included / excluded in our analysis by considering
their *scope, uniqueness and timeframe* (15).

#### Scope

We will include medications based on their drug type and route.

- Drug type. As described above, we will include medications within BNF
  chapters 1, 2, 3, 4, 6, 7, 8, 9, and 10. Other BNF chapters include
  mainly short course treatments (e.g. anti-infectives), non-oral and
  specialist products, and devices which are not within the scope of
  this work.
- Route. We will only include medications that are orally administered.

It will not be possible to distinguish as required (PRN) prescriptions
from regular prescriptions, and so all medications will be assumed
regular.

#### Uniqueness

Medicines will be counted at BNF substance level, so different strengths
and formulations of the same substance count as one medicine.
Combination products have their own BNF substance codes and will be
counted as a single medicine, and not broken down into their constituent
parts.

#### Timeframe

Conceptually, for a medicine to be discontinued, it must be first in
*chronic* use, i.e. being used on the index date, and regularly prior to
that. There is no consensus regarding how to define a chronic
prescription within electronic health record data. OpenSAFELY-TPP lacks
data to show the clinician-intended duration for each prescription, and
therefore assumptions about the length of each prescription are required
to establish what a person could have been taking on any given date. It
has previously been shown that for five of the commonest medicines, 92%
were prescribed for 28 or 56 days, with the remainder being prescribed
for 7 or 84 days (16).

Chronic use is defined once, and this single definition is used to count
and describe chronic medicines at BNF substance level (Objective 1), and
to identify chronic users of each medication class for discontinuation
analyses (Objective 2). A medicine is classed as chronic if all of the
following are true:

- In the 180 days up to and including the index date:
  - It is prescribed two or more times (*regular*)
  - There are \>=21 days between the oldest and the most recent
    prescriptions (*sustained*)
- In the 90 days up to and including the index date:
  - It is prescribed once or more (*recent*)

## Outcome - medication discontinuation

### Medications of interest

Chronic use on the index date and discontinuation over the subsequent 2
years will then be assessed at the level of the medication classes
pre-specified in <a href="#tbl-meds" class="quarto-xref">Table 1</a>.
These classes have been chosen to reflect those known to be common in
this population (2,17), and those identified as targets for
discontinuation (7,18). A class will be considered in chronic use if
prescriptions of any medicine within it meet the chronic definition. We
will capture the first discontinuation event only, and switching between
medicines within a class will not be counted as discontinuation.

<div id="tbl-meds">

Table 1: Medication classes that will be studied for discontinuation. An
\* (wildcard) is used where possible to denote the situation where a
higher BNF hierarchy level only contains substances of that class

| Medication class | British National Formulary (BNF) code(s) |
|----|----|
| Proton pump inhibitors | 010305\* (Proton pump inhibitors) |
| Loop diuretics | 020202\* (Loop diuretics), 0202040B0 (Furosemide + Amiloride), 0202040D0 (Loop diuretics + Amiloride), 0202040T0 (Loop diuretics + Spironolactone), 0202040U0 (Loop diuretics + Triamterene), 0202080C0 (Bumetanide + Potassium), 0202080K0 (Furosemide + Potassium) |
| Potassium-sparing diuretics | 020203\* (Potassium-sparing diuretics and aldosterone antagonists), 020204\* (Potassium-sparing diuretics + other diuretics) |
| Renin-angiotensin system drugs | 020505\* (Drugs affecting the renin-angiotensin system), 0206020Z0 (Valsartan + Amlodipine) |
| Direct oral anticoagulants | 0208020AA (Edoxaban), 0208020X0 (Dabigatran), 0208020Y0 (Rivaroxaban), 0208020Z0 (Apixaban) |
| Statins | 0212000B0 (Atorvastatin), 0212000C0 (Cerivastatin), 0212000M0 (Fluvastatin), 0212000X0 (Pravastatin), 0212000AA (Rosuvastatin), 0212000Y0 (Simvastatin), 0212000AC (Simvastatin + Ezetimibe), 0212000AJ (Simvastatin + Fenofibrate) |
| Sulfonylureas | 0601021\* (Sulfonylureas) |
| Biguanides | 0601022\* (Metformin), 0601023AJ (Metformin + Alogliptin), 0601023AP (Metformin + Canagliflozin), 0601023AL (Metformin + Dapagliflozin), 0601023AR (Metformin + Empagliflozin), 0601023AF (Metformin + Linagliptin), 0601023W0 (Metformin + Pioglitazone), 0601023V0 (Metformin + Rosiglitazone), 0601023AH (Metformin + Saxagliptin), 0601023AD (Metformin + Sitagliptin), 0601023Z0 (Metformin + Vildagliptin) |
| SGLT2 inhibitors | 0601023AM (Canagliflozin), 0601023AG (Dapagliflozin), 0601023AN (Empagliflozin), 0601023AX (Ertugliflozin), 0601023AP (Canagliflozin + Metformin), 0601023AL (Dapagliflozin + Metformin), 0601023AV (Dapagliflozin + Saxagliptin), 0601023AY (Empagliflozin + Linagliptin), 0601023AR (Empagliflozin + Metformin) |
| Oral iron | 0901011\* (Oral iron) |
| NSAIDs | 100101\* (Non-steroidal anti-inflammatory drugs), 0407010AD (Ibuprofen + Paracetamol), 0407041AE (Naproxen + Sumatriptan), 0407041AF (Celecoxib), 0407041U0 (Tolfenamic acid) |

</div>

### Defining discontinuation

Within OpenSAFELY-TPP the duration of each prescription is unknown, and
there is no standardised way of defining discontinuation within
electronic healthcare record data. We will identify discontinuation
events as the absence of continued prescribing (a *gap* in prescribing).
Methodological work comparing definitions in electronic health data has
found that short gaps (30 to 60 days) may often not reflect true
discontinuation, and has suggested gaps of at least 90 days (19).

**Discontinuation** of a medication class will be defined as the first
period of *90 days or more* without a prescription for any medicine in
the class (<a href="#tbl-meds" class="quarto-xref">Table 1</a>), counted
from the last prescription on or before the index date, or from any
subsequent prescription.

The **date of discontinuation** will be defined as the last day of this
gap (i.e. the date of the last prescription plus 90 days).

Dose reductions will not be captured, as dosing information is not
easily analysable in OpenSAFELY-TPP.

If follow-up ends before the 90-day gap has been completed, the class is
not counted as discontinued. We will also report the proportion of
discontinued medicine classes that are prescribed again within 12 months
of the date of discontinuation.

## Covariates

We will ascertain the following covariates to describe each cohort:

- Time-fixed covariates:
  - Sex (male, female)
  - Ethnicity (5 categories, plus unknown)
- Covariates measured on each index date:
  - Age (years)
  - Index of Multiple Deprivation (IMD) quintile
  - Region
  - Cambridge Multimorbidity Score (CMS), using the modified
    21-condition SNOMED code version from Tsang et al. (20)
  - Diabetes (code ever recorded up to and including index date)
  - Previous cardiovascular disease (code ever recorded up to and
    including index date)
  - Albuminuria category - A1 (\<3 mg/mmol), A2 (3-30 mg/mmol), A3 (\>30
    mg/mmol), or missing, derived from the most recent urine
    albumin:creatinine ratio measurement (or converted urine
    protein:creatinine ratio measurement) in the 24 months up to and
    including the index date (12,21)
  - eGFR on the index date (the second measurement of the qualifying
    pair)
  - The number of chronic medicines
  - Calendar period of index date (2011-2013, 2014-2016, 2017-2019,
    2020-2021, 2022-2023)

## Statistical methods

All analyses will be conducted separately within each CKD stage cohort
(G3a, G3b, G4, G5). As individuals can contribute to multiple cohorts,
results will not be pooled.

### Cohort characteristics

We will produce a flowchart to show the numbers of individuals that are
included / excluded at each stage of cohort development. The total
number of unique individuals contributing to at least one CKD stage
cohort, and the number contributing to one, two, three or all four
cohorts, will also be reported. To describe agreement between
SNOMED-coded CKD and eGFR-defined CKD, with respect to the index dates
for each cohort, we will report:

- The stage of the most recent prior CKD code - ‘none’ if missing
- The timing of the first code for that stage or worse (checking 1 year
  before and 1 year after)

Descriptive statistics will be used to describe baseline characteristics
of each cohort at inclusion: medians and interquartile ranges for
continuous variables, and frequencies and percentages for categorical
variables.

### Baseline prescribing

For each cohort at baseline we will present:

1.  The total number of chronic medicines per person, and the
    proportions without polypharmacy (0-4 medicines), with polypharmacy
    (5-9 medicines) and with hyperpolypharmacy (10+ medicines). In this
    instance, given our restriction to chronic oral medicines only, the
    proportion with polypharmacy/hyperpolypharmacy will be lower than in
    other studies.
2.  The proportions of individuals with chronic use of each medication
    class in <a href="#tbl-meds" class="quarto-xref">Table 1</a>.

The number of chronic medicines will be stratified by age, sex,
ethnicity and deprivation.

### Medication discontinuation

To examine discontinuation during follow up, we will analyse each
medication class in each CKD cohort. Each analysis population will
consist of chronic users of that class on the index date. Time zero will
be the index date. Death and initiation of KRT will be treated as
competing events, and individuals will be censored at the end of the
2-year follow-up period or end of registration.

Cumulative incidence functions (CIFs) for discontinuation will be
estimated for each medication class within each CKD stage cohort,
accounting for death and initiation of KRT as competing events. For all
medication classes, the cumulative incidence of discontinuation at 6
months, 1 and 2 years after the index date, and the number of
individuals at risk, will be presented in a summary table. CIF curves
will be plotted only for statins and proton-pump inhibitors.

As an exploratory analysis, factors associated with discontinuation of
statins and proton-pump inhibitors will be explored using regression
models including the covariates listed above.

### Software

All analyses will be run on the OpenSAFELY Data Analytics Platform. Data
extraction scripts will be written using the electronic health record
query language (ehrQL), and data processing and analysis scripts will be
written using R. OpenSAFELY tightly controls the version of R (4.6.1)
and the available packages that can be
[used](https://github.com/opensafely-core/r-docker/blob/main/v3/packages.md)
in order to maximise reproducibility of code, and to enable local
testing.

### Sensitivity analyses

Sensitivity analyses will explore the effect of:

- Varying the criteria for entry into the cohort - exploring the effect
  on cohort numbers and index dates:
  - Enter the first time that 1x eGFR dips below the threshold
  - Enter the first time 2x eGFR 90+ days apart below the threshold
    occur, and ignore intervening higher values
- Varying the definition of a chronic medication use (using different
  numbers and timeframes of prescriptions).
- Defining discontinuation in different ways:
  - Varying the fixed length gap to 120 and 180 days.
  - Using a gap length that is allowed to vary per person, per
    medication class - for statins and proton-pump inhibitors only. This
    gap will be defined as the average prescription duration (APD) + 90
    days, where the APD is calculated from the gaps between consecutive
    prescription dates in the 180 days up to and including the index
    date for each substance in the class. The mean gap is rounded to the
    nearest 7, 14, 28, 56, or 84 days (the typical prescribing durations
    in English primary care (16)) and the class APD is the longest of
    these.

### Statistical disclosure control

All outputs will adhere to OpenSAFELY’s statistical disclosure control
principles: all counts will be rounded to the nearest 5 and counts of 7
or fewer will be suppressed.

## Planned tables and figures

- Planned figure 1: Flowchart of cohort inclusion
- Planned table 1: Baseline characteristics of the population, by CKD
  stage
- Planned table 2: Total numbers of chronic medicines and medicine class
  use on the index date, by CKD stage
- Planned table 3: Cumulative incidence of discontinuation at 6 months,
  1 and 2 years, by medication class and CKD stage
- Planned figure 2: Cumulative incidence of discontinuation over 2 years
  for statins and proton-pump inhibitors, by CKD stage
- Planned table 4 (exploratory): Factors associated with discontinuation
  of statins and proton-pump inhibitors, by CKD stage

## Study limitations

- Information on medication dispensing, adherence, drug quantity and
  duration is not recorded and therefore inference is made about the
  length of time someone will have possession of a given medicine,
  leading to potential misclassification of discontinuation events.
- Not all discontinuation is reflective of intentional deprescribing.
  Some prescription gaps observed may for example reflect poor adherence
  or the individual obtaining the medication via an alternative route.
- Dosage information is not readily available and so deprescribing dose
  reductions are not captured.
- As-required (PRN) prescriptions cannot be distinguished from regular
  ones and so some prescriptions issued less frequently may actually
  just reflect an alternative dosing schedule.
- Routine creatinine testing is more frequent in some groups
  (e.g. people with diabetes), which may affect when stages are
  detected.
- The study period includes the COVID-19 pandemic, which disrupted
  routine prescribing and monitoring.

# Other information

## Project governance

NHS England is the data controller for OpenSAFELY-TPP; TPP is the data
processor. All analyses are run within TPP’s secure environment, and
only aggregate outputs that pass statistical disclosure control are
released. All code is publicly available on
[GitHub](https://github.com/opensafely/ckd-deprescribing/tree/main).

This study is approved by NHS England as OpenSAFELY project
\[POS-2026-3016\], and has ethical approval from the University of
Bristol Research Ethics Committee (ref 29306). The current approval
covers CKD stages G4–G5 from March 2022 onwards. An amendment will be
requested to extend this to stages G3a–G3b and the 2011–2023 study
window. Analyses outside the current approval will only be run if the
amendment is approved.

## Patient and public involvement (PPI)

This study is part of the NIHR funded project **DEPrescribing In peopLe
Living with advanced Chronic Kidney Disease (DEPILL-CKD): understanding
patterns and outcomes**. The wider project benefits from regular
contributions from the 14-person DEPILL-CKD PPI group which consists of
people from diverse communities across a spectrum of ages and genders.

PPI work is also guided by the Bristol grassroots organisation [Caafi
Health](https://www.caafihealth.org.uk/) who have allocated a Health
Ambassador to the project to aid recruitment to the PPI group, help
facilitate PPI meetings and contribute to dissemination of findings.

The PPI group helped to develop this study and led to expansion in the
cohorts to study (including all ages rather than limiting to older
people) and expressed opinions about studying certain types of
medicines. The PPI group will also aid with interpretation and
contextualisation of the study findings and also in dissemination.

## Funding

Matthew Letts, Doctoral Research Fellow \[NIHR306430\] is funded by the
National Institute for Health and Care Research (NIHR) for this research
project. The views expressed are those of the author(s) and not
necessarily those of the NIHR, NHS or the UK Department of Health and
Social Care.

# References

<div id="refs" class="references csl-bib-body">

<div id="ref-Hawthorne2023" class="csl-entry">

<span class="csl-left-margin">1.
</span><span class="csl-right-inline">Hawthorne G, Lightfoot CJ, Smith
AC, Khunti K, Wilkinson TJ. Multimorbidity prevalence and patterns in
chronic kidney disease: Findings from an observational multicentre UK
cohort study. International Urology and Nephrology. 2023;55(8):2047–57.
doi:[10.1007/s11255-023-03516-1](https://doi.org/10.1007/s11255-023-03516-1)</span>

</div>

<div id="ref-vanOosten2021" class="csl-entry">

<span class="csl-left-margin">2.
</span><span class="csl-right-inline">Oosten MJM van, Logtenberg SJJ,
Hemmellder MH, Leegte MJH, Bilo HJG, Jager KJ, et al. Polypharmacy and
medication use in patients with chronic kidney disease with and without
kidney replacement therapy compared to matched controls. Clinical Kidney
Journal. 2021;14(12):2497–523.
doi:[10.1093/ckj/sfab120](https://doi.org/10.1093/ckj/sfab120)</span>

</div>

<div id="ref-Fried2014" class="csl-entry">

<span class="csl-left-margin">3.
</span><span class="csl-right-inline">Fried TR, O’Leary J, Towle V,
Goldstein MK, Trentalange M, Martin DK. Health outcomes associated with
polypharmacy in community-dwelling older adults: A systematic review.
Journal of the American Geriatrics Society. 2014;62(12):2261–72.
doi:[10.1111/jgs.13153](https://doi.org/10.1111/jgs.13153)</span>

</div>

<div id="ref-DHSC2021" class="csl-entry">

<span class="csl-left-margin">4.
</span><span class="csl-right-inline">UK Department of Health & Social
Care. Good for you, good for us, good for everybody \[Electronic Book\]
\[Internet\]. 2021. Available from:
<https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/1019475/good-for-you-good-for-us-good-for-everybody.pdf></span>

</div>

<div id="ref-WHO2023" class="csl-entry">

<span class="csl-left-margin">5.
</span><span class="csl-right-inline">World Health Organization.
Medication without harm: Policy brief. World Health Organization;
2023.</span>

</div>

<div id="ref-Laville2020" class="csl-entry">

<span class="csl-left-margin">6.
</span><span class="csl-right-inline"><span class="nocase">Laville SM,
Gras-Champel V, Moragny J, Metzger M, Jacquelinet C, Combe C, et
al.</span> Adverse drug reactions in patients with CKD \[Journal
Article\]. Clinical Journal of the American Society of Nephrology.
2020;15(8):1090–102.
doi:[10.2215/cjn.01030120](https://doi.org/10.2215/cjn.01030120)</span>

</div>

<div id="ref-Mohottige2021" class="csl-entry">

<span class="csl-left-margin">7.
</span><span class="csl-right-inline">Mohottige D, Manley HJ, Hall RK.
Less is more: Deprescribing medications in older adults with kidney
disease: A review. Kidney360. 2021;2(9):1510–22.</span>

</div>

<div id="ref-Colombijn2024" class="csl-entry">

<span class="csl-left-margin">8.
</span><span class="csl-right-inline">Colombijn JMT, Idema DL, Van Beem
S, Blokland AM, Van Der Braak K, Handoko ML, et al. Representation of
patients with chronic kidney disease in clinical trials of
cardiovascular disease medications. JAMA Network Open.
2024;7(3):e240427.
doi:[10.1001/jamanetworkopen.2024.0427](https://doi.org/10.1001/jamanetworkopen.2024.0427)</span>

</div>

<div id="ref-Reeve2022" class="csl-entry">

<span class="csl-left-margin">9.
</span><span class="csl-right-inline"><span class="nocase">Reeve J et
al.</span> Deprescribing medicines in older people living with
multimorbidity and polypharmacy: The TAILOR evidence synthesis. Health
Technology Assessment. 2022;26(32):1–148.
doi:[10.3310/AAFO2475](https://doi.org/10.3310/AAFO2475)</span>

</div>

<div id="ref-Veronese2024" class="csl-entry">

<span class="csl-left-margin">10.
</span><span class="csl-right-inline"><span class="nocase">Veronese N et
al.</span> Efficacy of deprescribing on health outcomes: An umbrella
review of systematic reviews with meta-analysis of randomized controlled
trials. Ageing Research Reviews. 2024;95:102237.
doi:[10.1016/j.arr.2024.102237](https://doi.org/10.1016/j.arr.2024.102237)</span>

</div>

<div id="ref-Langford2025" class="csl-entry">

<span class="csl-left-margin">11.
</span><span class="csl-right-inline">Langford AV, Warriach I, McEvoy
AM, Karaim E, Chand S, Turner JP, et al. What do clinical practice
guidelines say about deprescribing? A scoping review. BMJ Quality &
Safety. 2025;34(1):e017101.
doi:[10.1136/bmjqs-2024-017101](https://doi.org/10.1136/bmjqs-2024-017101)</span>

</div>

<div id="ref-Stevens2024" class="csl-entry">

<span class="csl-left-margin">12.
</span><span class="csl-right-inline">Stevens PE, Ahmed SB, Carrero JJ,
Foster B, Francis A, Hall RK, et al. KDIGO 2024 clinical practice
guideline for the evaluation and management of chronic kidney disease.
Kidney International. 2024;105(4):S117–314.
doi:[10.1016/j.kint.2023.10.018](https://doi.org/10.1016/j.kint.2023.10.018)</span>

</div>

<div id="ref-DHSC2022" class="csl-entry">

<span class="csl-left-margin">13.
</span><span class="csl-right-inline">Department of Health and Social
Care. Data saves lives: Reshaping health and social care with data
\[Policy paper\] \[Internet\]. Department of Health; Social Care; 2022
Jun. Available from:
<https://www.gov.uk/government/publications/data-saves-lives-reshaping-health-and-social-care-with-data></span>

</div>

<div id="ref-Santhakumaran2024" class="csl-entry">

<span class="csl-left-margin">14.
</span><span class="csl-right-inline">Santhakumaran S, Fisher L, Zheng
B, Mahalingasivam V, Plumb L, Parker EPK, et al. Identification of
patients undergoing chronic kidney replacement therapy in primary and
secondary care data: Validation study based on OpenSAFELY and UK renal
registry. BMJ Medicine. 2024;3(1):e000807.
doi:[10.1136/bmjmed-2023-000807](https://doi.org/10.1136/bmjmed-2023-000807)</span>

</div>

<div id="ref-Goedken2016" class="csl-entry">

<span class="csl-left-margin">15.
</span><span class="csl-right-inline">Goedken AM, Lund BC, Cook EA,
Schroeder MC, Brooks JM. Application of a framework for determining
number of drugs. BMC Research Notes. 2016;9(1).
doi:[10.1186/s13104-016-2076-5](https://doi.org/10.1186/s13104-016-2076-5)</span>

</div>

<div id="ref-Mackenna2025" class="csl-entry">

<span class="csl-left-margin">16.
</span><span class="csl-right-inline">Mackenna B, Brown AD, Croker R,
Walker AJ, Goldacre B, Tsiachristas A, et al. Variation in duration of
repeat prescriptions: A primary care cohort study in England. British
Journal of General Practice. 2025;75(756):e448–56.
doi:[10.3399/bjgp.2024.0326](https://doi.org/10.3399/bjgp.2024.0326)</span>

</div>

<div id="ref-Schmidt2019" class="csl-entry">

<span class="csl-left-margin">17.
</span><span class="csl-right-inline">Schmidt IM, Hübner S, Nadal J,
Titze S, Schmid M, Bärthlein B, et al. Patterns of medication use and
the burden of polypharmacy in patients with chronic kidney disease: The
German Chronic Kidney Disease study. Clinical Kidney Journal.
2019;12(5):663–72.
doi:[10.1093/ckj/sfz046](https://doi.org/10.1093/ckj/sfz046)</span>

</div>

<div id="ref-Triantafylidis2018" class="csl-entry">

<span class="csl-left-margin">18.
</span><span class="csl-right-inline">Triantafylidis LK, Hawley CE,
Perry LP, Paik JM. The role of deprescribing in older adults with
chronic kidney disease. Drugs & Aging. 2018;35(11):973–84.
doi:[10.1007/s40266-018-0593-8](https://doi.org/10.1007/s40266-018-0593-8)</span>

</div>

<div id="ref-Dublin2025" class="csl-entry">

<span class="csl-left-margin">19.
</span><span class="csl-right-inline">Dublin S, Albertson-Junkans L,
Pham Nguyen TP, Pavon JM, Hastings SN, Maciejewski ML, et al. Defining
key deprescribing measures from electronic health data: A multisite data
harmonization project. Journal of the American Geriatrics Society.
2025;73(2):399–410.
doi:[10.1111/jgs.19280](https://doi.org/10.1111/jgs.19280)</span>

</div>

<div id="ref-Tsang2023" class="csl-entry">

<span class="csl-left-margin">20.
</span><span class="csl-right-inline">Tsang RSM, Joy M, Whitaker H,
Sheppard JP, Williams J, Sherlock J, et al. Development of a modified
Cambridge Multimorbidity Score for use with SNOMED CT: An observational
English primary care sentinel network study. British Journal of General
Practice. 2023;73(731):e435–42.
doi:[10.3399/BJGP.2022.0235](https://doi.org/10.3399/BJGP.2022.0235)</span>

</div>

<div id="ref-Grams2018" class="csl-entry">

<span class="csl-left-margin">21.
</span><span class="csl-right-inline">Grams ME, Sang Y, Ballew SH,
Carrero JJ, Djurdjev O, Heerspink HJL, et al. Predicting timing of
clinical outcomes in patients with chronic kidney disease and severely
decreased glomerular filtration rate. Kidney International.
2018;93(6):1442–51.
doi:[10.1016/j.kint.2018.01.009](https://doi.org/10.1016/j.kint.2018.01.009)</span>

</div>

</div>
