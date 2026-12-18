-- Scale check: all-payer and by-payer counts for the chronic-condition scope, 2022 to 2024.
-- Same filters as chronic_conditions_2022_2024.sql (NYC hospitals, ages 18 to 69, admitted through
-- the emergency department, principal CCSR END003, CIR019 or RSP008), plus the all-ages, all-admissions total.
SELECT CASE ccsr_diagnosis_code WHEN 'END003' THEN 'DM' WHEN 'CIR019' THEN 'HF' ELSE 'COPD' END AS c,
 count(*) AS all_ages_all_admissions,
 count(*) FILTER (WHERE age_group IN ('18 to 29','30 to 49','50 to 69','18-29','30-49','50-69') AND ed_indicator) AS scope_all_payers,
 count(*) FILTER (WHERE age_group IN ('18 to 29','30 to 49','50 to 69','18-29','30-49','50-69') AND ed_indicator AND payment_typology_1 = 'Self-Pay') AS scope_uninsured,
 count(*) FILTER (WHERE age_group IN ('18 to 29','30 to 49','50 to 69','18-29','30-49','50-69') AND ed_indicator AND payment_typology_1 IN ('Private Health Insurance','Blue Cross/Blue Shield')) AS scope_commercial,
 count(*) FILTER (WHERE age_group IN ('18 to 29','30 to 49','50 to 69','18-29','30-49','50-69') AND ed_indicator AND payment_typology_1 = 'Medicaid') AS scope_medicaid,
 count(*) FILTER (WHERE age_group IN ('18 to 29','30 to 49','50 to 69','18-29','30-49','50-69') AND ed_indicator AND payment_typology_1 = 'Medicare') AS scope_medicare
FROM ny_sparcs_raw_discharges
WHERE discharge_year IN (2022, 2023, 2024)
  AND hospital_county IN ('Bronx', 'Kings', 'New York', 'Manhattan', 'Queens', 'Richmond')
  AND ccsr_diagnosis_code IN ('END003', 'CIR019', 'RSP008')
GROUP BY 1 ORDER BY 1;
