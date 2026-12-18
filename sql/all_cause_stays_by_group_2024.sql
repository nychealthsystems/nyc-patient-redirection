-- All hospital stays (all causes, all ages, all admission types, newborn stays included), 2024, NYC hospitals, by hospital group.
-- Same inclusion rules as the condition queries, with no diagnosis filter. Used for the all-cause total on the Summary tab.
-- Groups: hh = NYC Health + Hospitals, sn = other safety net, other = not safety net (code/groups.py).
SELECT CASE WHEN facility_id IN ('001165','001172','001186','001294','001301','001438','001445','001454','001626','001633','001692') THEN 'hh'
            WHEN facility_id IN ('001178','001286','001309','001315','001288','001628','001629','001305','001293','001168','001169','003058','001439','001324','001637','001738','001176','001320','001635','001318','001638','001639','001469','001304','003975') THEN 'sn'
            ELSE 'other' END AS g,
       count(*) AS n,
       count(*) FILTER (WHERE type_of_admission = 'Newborn') AS newborn
FROM ny_sparcs_raw_discharges
WHERE discharge_year = 2024
  AND hospital_county IN ('Bronx','Kings','New York','Manhattan','Queens','Richmond')
GROUP BY 1 ORDER BY 1;
