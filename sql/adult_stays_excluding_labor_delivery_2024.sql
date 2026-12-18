-- Adult hospital stays (age 18 and over), 2024, NYC hospitals, excluding labor and delivery, by hospital group.
-- Labor and delivery = principal diagnosis in the CCSR Pregnancy, childbirth and the puerperium chapter (PRG).
-- all_adult_non_ld: every such stay, all causes (denominator on the Summary tab).
-- cm, copd, frac_first, frac_followup: the conditions on this site, adults only (numerator). None of them is a PRG code.
-- Groups: hh = NYC Health + Hospitals, sn = other safety net, other = not safety net (code/groups.py).
SELECT CASE WHEN facility_id IN ('001165','001172','001186','001294','001301','001438','001445','001454','001626','001633','001692') THEN 'hh'
            WHEN facility_id IN ('001178','001286','001309','001315','001288','001628','001629','001305','001293','001168','001169','003058','001439','001324','001637','001738','001176','001320','001635','001318','001638','001639','001469','001304','003975') THEN 'sn'
            ELSE 'other' END AS g,
       count(*) AS all_adult_non_ld,
       count(*) FILTER (WHERE ccsr_diagnosis_code LIKE 'CIR%' OR ccsr_diagnosis_code IN ('END002','END003')) AS cm,
       count(*) FILTER (WHERE ccsr_diagnosis_code = 'RSP008') AS copd,
       count(*) FILTER (WHERE ccsr_diagnosis_code IN ('INJ001','INJ002','INJ003','INJ004','INJ005','INJ006')) AS frac_first,
       count(*) FILTER (WHERE ccsr_diagnosis_code IN ('INJ038','INJ039','INJ040','INJ041','INJ042','INJ043')) AS frac_followup
FROM ny_sparcs_raw_discharges
WHERE discharge_year = 2024
  AND hospital_county IN ('Bronx','Kings','New York','Manhattan','Queens','Richmond')
  AND age_group NOT IN ('0-17','0 to 17')
  AND ccsr_diagnosis_code NOT LIKE 'PRG%'
GROUP BY 1 ORDER BY 1;
