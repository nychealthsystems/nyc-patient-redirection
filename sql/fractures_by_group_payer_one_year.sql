-- Fracture stays by hospital group and payer, ONE discharge year (run for 2018 to 2024 and add).
-- NYC hospitals, ages 18 to 69. First stays CCSR INJ001-INJ006; follow-up stays INJ038-INJ043.
-- Groups: hh = NYC Health + Hospitals, sn = other safety net, other = not safety net (code/groups.py).
SELECT CASE WHEN facility_id IN ('001165','001172','001186','001294','001301','001438','001445','001454','001626','001633','001692') THEN 'hh'
            WHEN facility_id IN ('001178','001286','001309','001315','001288','001628','001629','001305','001293','001168','001169','003058','001439','001324','001637','001738','001176','001320','001635','001318','001638','001639','001469','001304','003975') THEN 'sn'
            ELSE 'other' END AS g,
       CASE WHEN ccsr_diagnosis_code IN ('INJ001','INJ002','INJ003','INJ004','INJ005','INJ006') THEN 'f' ELSE 's' END AS stay,
       CASE WHEN payment_typology_1 = 'Self-Pay' THEN 'U'
            WHEN payment_typology_1 IN ('Private Health Insurance','Blue Cross/Blue Shield') THEN 'C'
            WHEN payment_typology_1 = 'Medicaid' THEN 'MD'
            WHEN payment_typology_1 = 'Medicare' THEN 'MC' ELSE 'O' END AS p,
       count(*) AS n, round(sum(total_costs)) AS cost, round(sum(total_charges)) AS charges
FROM ny_sparcs_raw_discharges
WHERE discharge_year = YEAR
  AND hospital_county IN ('Bronx','Kings','New York','Manhattan','Queens','Richmond')
  AND age_group IN ('18 to 29','30 to 49','50 to 69','18-29','30-49','50-69')
  AND ccsr_diagnosis_code IN ('INJ001','INJ002','INJ003','INJ004','INJ005','INJ006','INJ038','INJ039','INJ040','INJ041','INJ042','INJ043')
GROUP BY 1,2,3 ORDER BY 1,2,3;
