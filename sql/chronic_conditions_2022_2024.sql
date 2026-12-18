-- Diabetes with complication, heart failure and COPD admissions through the emergency department,
-- NYC hospitals, ages 18 to 69, discharge years 2022 to 2024.
-- One row per hospital x condition x payer x APR severity level.
-- Run against the GrayTrail "health" database (table ny_sparcs_raw_discharges, a copy of the
-- NYS SPARCS de-identified inpatient discharge file).
SELECT facility_id AS fid,
       CASE ccsr_diagnosis_code WHEN 'END003' THEN 'DM' WHEN 'CIR019' THEN 'HF' WHEN 'RSP008' THEN 'COPD' END AS c,
       CASE WHEN payment_typology_1 = 'Self-Pay' THEN 'U'
            WHEN payment_typology_1 = 'Medicaid' THEN 'M'
            ELSE 'C' END AS p,
       apr_severity_code AS s,
       count(*) AS n,
       round(avg(length_of_stay), 3) AS los,
       round(avg(total_costs)) AS cost,
       count(*) FILTER (WHERE patient_disposition = 'Left Against Medical Advice') AS ama
FROM ny_sparcs_raw_discharges
WHERE discharge_year IN (2022, 2023, 2024)
  AND hospital_county IN ('Bronx', 'Kings', 'New York', 'Manhattan', 'Queens', 'Richmond')
  AND age_group IN ('18 to 29', '30 to 49', '50 to 69', '18-29', '30-49', '50-69')
  AND ed_indicator
  AND ccsr_diagnosis_code IN ('END003', 'CIR019', 'RSP008')
  AND payment_typology_1 IN ('Self-Pay', 'Medicaid', 'Private Health Insurance', 'Blue Cross/Blue Shield')
GROUP BY 1, 2, 3, 4
ORDER BY 1, 2, 3, 4;
