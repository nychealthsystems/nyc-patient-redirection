# Patient Redirection and Hospital Business Practices: Initial Look at Public Data

An initial look, from public hospital discharge data, at whether New York City hospitals send uninsured
patients elsewhere for follow-up care, and whether uninsured patients get shorter hospital stays than
commercially insured patients with the same severity of illness.

> **This is an exploratory analysis, done purely to generate insights. It is not an official report, finding or position.**

**Dashboard:** `index.html` (eight letter-size pages). The last page explains methods, data sources
and limits.

## What it shows

| Page | Question | Data |
|------|----------|------|
| 1 | Summary and potential policy avenues | |
| 2 | Where do uninsured patients get fracture follow-up stays, by hospital? | 2018 to 2024 |
| 3 | Diabetes, heart failure and COPD combined: are uninsured stays shorter, same severity? | ED admissions, 2022 to 2024 |
| 4 to 6 | The same for diabetes, heart failure and COPD separately | ED admissions, 2022 to 2024 |
| 7 | Cost of uninsured fracture follow-up stays, and how readmissions could be measured | 2018 to 2024 |
| 8 | Notes: how this was made, data sources, definitions, cost method, limits | |

## How this was made

Claude, Anthropic's AI model, did the analysis, wrote the code and drafted the pages in Claude Duet,
an Anthropic app. Claude ran every query through the
GrayTrail connector, which gives read-only SQL access to a copy of the public SPARCS discharge file.

## Data sources

- **NYS SPARCS Hospital Inpatient Discharges (De-identified), 2018 to 2024**, NYS Department of Health,
  health.data.ny.gov. One row per hospital stay.
- **DOHMH safety-net hospital list**, used to group hospitals (`code/groups.py`).
- **AHRQ CCSR** diagnosis categories and **3M APR-DRG severity of illness** levels, as published in SPARCS.

## Costs

Cost is the SPARCS "Total Costs" field: each stay's billed charges multiplied by that hospital's
cost-to-charge ratios, which NYSDOH takes from the hospital's annual Institutional Cost Report. It
measures what the hospital spent on that inpatient stay. It does not include physician fees billed
separately, outpatient or clinic care, or what any insurer or patient paid.

## Repository

```
index.html                      the dashboard
sql/
  fractures_by_hospital_one_year.sql   run once per year, 2018 to 2024, and add the results
  chronic_conditions_2022_2024.sql     diabetes, heart failure and COPD, by hospital, payer and severity
data/
  fractures_by_hospital_2018_2024.csv  output of the fracture query, summed over 2018 to 2024
  chronic_conditions_2022_2024.csv     output of the chronic-condition query
code/
  groups.py    hospital groups (NYC Health + Hospitals, other safety net, not safety net)
  agg.py       totals by hospital group -> build/frac.json
  chron.py     severity adjustment -> build/chron.json
  build.py     builds index.html
  style.css
```

To rebuild from the saved query results, run from the repository root with Python 3 (no packages needed):

```
python3 code/agg.py && python3 code/chron.py && python3 code/build.py
```

Column names in `data/fractures_by_hospital_2018_2024.csv`: `uf`/`us` uninsured first/follow-up stays;
`i_f`/`i_s` Medicaid or commercial; `mf`/`ms` Medicare; `o_f`/`o_s` other payers; `us_cost`, `uf_cost`
uninsured follow-up/first stay costs; `alls_cost`, `allf_cost` all-payer follow-up/first stay costs.
In `data/chronic_conditions_2022_2024.csv`: `c` condition (DM, HF, COPD); `p` payer (U uninsured,
C commercial, M Medicaid); `s` APR severity level; `n` stays; `los` average days; `cost` average cost;
`ama` stays ending in leaving against medical advice.

## Limits

Counts are hospital stays, not people: the public file has no patient identifier, so it cannot link a
first stay to a later one or measure readmissions. Insurance is as recorded at discharge. Uninsured
counts at single hospitals are small.
