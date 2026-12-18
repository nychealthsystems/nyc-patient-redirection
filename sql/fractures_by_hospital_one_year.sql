-- Fracture stays by hospital and payer for ONE discharge year (run once for each year 2018 to 2024
-- and add the results; the table is too large to scan all years in one query).
-- NYC hospitals, ages 18 to 69. Replace 2024 with each year.
-- First stays: CCSR INJ001 to INJ006 (fracture, initial encounter).
-- Follow-up stays: CCSR INJ038 to INJ043 (fracture, subsequent encounter).
-- Payer groups from the primary expected payer (payment_typology_1):
--   u = Self-Pay (uninsured); i = Medicaid, Private Health Insurance or Blue Cross/Blue Shield;
--   m = Medicare; o = all other payers.
WITH s AS (
  SELECT facility_id,
         CASE WHEN ccsr_diagnosis_code IN ('INJ001','INJ002','INJ003','INJ004','INJ005','INJ006') THEN 'f' ELSE 's' END AS stay,
         CASE WHEN payment_typology_1 = 'Self-Pay' THEN 'u'
              WHEN payment_typology_1 IN ('Medicaid','Private Health Insurance','Blue Cross/Blue Shield') THEN 'i'
              WHEN payment_typology_1 = 'Medicare' THEN 'm' ELSE 'o' END AS payer,
         total_costs
  FROM ny_sparcs_raw_discharges
  WHERE discharge_year = 2024
    AND hospital_county IN ('Bronx','Kings','New York','Manhattan','Queens','Richmond')
    AND age_group IN ('18 to 29','30 to 49','50 to 69','18-29','30-49','50-69')
    AND ccsr_diagnosis_code IN ('INJ001','INJ002','INJ003','INJ004','INJ005','INJ006',
                                'INJ038','INJ039','INJ040','INJ041','INJ042','INJ043')
)
SELECT facility_id AS fid,
       count(*) FILTER (WHERE payer='u' AND stay='f') AS uf,
       count(*) FILTER (WHERE payer='u' AND stay='s') AS us,
       count(*) FILTER (WHERE payer='i' AND stay='f') AS i_f,
       count(*) FILTER (WHERE payer='i' AND stay='s') AS i_s,
       count(*) FILTER (WHERE payer='m' AND stay='f') AS mf,
       count(*) FILTER (WHERE payer='m' AND stay='s') AS ms,
       count(*) FILTER (WHERE payer='o' AND stay='f') AS o_f,
       count(*) FILTER (WHERE payer='o' AND stay='s') AS o_s,
       sum(total_costs) FILTER (WHERE payer='u' AND stay='s') AS us_cost,
       sum(total_costs) FILTER (WHERE payer='u' AND stay='f') AS uf_cost,
       sum(total_costs) FILTER (WHERE stay='s') AS alls_cost,
       sum(total_costs) FILTER (WHERE stay='f') AS allf_cost
FROM s
GROUP BY facility_id
ORDER BY facility_id;
