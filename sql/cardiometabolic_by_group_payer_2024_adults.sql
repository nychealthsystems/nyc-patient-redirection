-- Cardiometabolic and COPD hospital stays by hospital group and payer, 2024, NYC hospitals, adults (18 and over), leaving out labor and delivery stays (CCSR PRG), all admission types.
-- Cardiometabolic (CM) = principal diagnosis CCSR CIR (all circulatory) plus END002 and END003 (diabetes). COPD = RSP008.
-- Groups: hh = NYC Health + Hospitals, sn = other safety net, other = not safety net (code/groups.py).
SELECT CASE WHEN facility_id IN ('001165','001172','001186','001294','001301','001438','001445','001454','001626','001633','001692') THEN 'hh'
            WHEN facility_id IN ('001178','001286','001309','001315','001288','001628','001629','001305','001293','001168','001169','003058','001439','001324','001637','001738','001176','001320','001635','001318','001638','001639','001469','001304','003975') THEN 'sn'
            ELSE 'other' END AS g,
       CASE WHEN ccsr_diagnosis_code = 'RSP008' THEN 'COPD' ELSE 'CM' END AS cond,
       CASE WHEN payment_typology_1 = 'Self-Pay' THEN 'U'
            WHEN payment_typology_1 IN ('Private Health Insurance','Blue Cross/Blue Shield') THEN 'C'
            WHEN payment_typology_1 = 'Medicaid' THEN 'MD'
            WHEN payment_typology_1 = 'Medicare' THEN 'MC' ELSE 'O' END AS p,
       count(*) AS n, round(sum(total_costs)) AS cost
FROM ny_sparcs_raw_discharges
WHERE discharge_year = 2024
  AND age_group NOT IN ('0-17','0 to 17')
  AND ccsr_diagnosis_code NOT LIKE 'PRG%'
  AND hospital_county IN ('Bronx','Kings','New York','Manhattan','Queens','Richmond')
  AND (ccsr_diagnosis_code LIKE 'CIR%' OR ccsr_diagnosis_code IN ('END002','END003','RSP008'))
GROUP BY 1,2,3 ORDER BY 1,2,3;
