-- 01_explore.sql
-- Preview the data
SELECT *
FROM `bigquery-public-data.noaa_hurricanes.hurricanes`
LIMIT 10;


-- How much data is there, and which years does it cover?
SELECT
  basin,
  MIN(SAFE_CAST(season AS INT64)) AS first_season,
  MAX(SAFE_CAST(season AS INT64)) AS last_season,
  COUNT(DISTINCT sid) AS storms,
  COUNT(*) AS observations
FROM `bigquery-public-data.noaa_hurricanes.hurricanes`
GROUP BY basin
ORDER BY storms DESC;
