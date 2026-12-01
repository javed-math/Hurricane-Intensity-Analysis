-- Question 1: has storm intensity changed?
-- 03_analysis.sql, Query A: intensity by decade, normalized per season
SELECT
  decade,
  COUNT(DISTINCT season) AS seasons,
  COUNT(*) AS storms,
  ROUND(COUNT(*) / COUNT(DISTINCT season), 1) AS storms_per_season,
  ROUND(AVG(peak_wind_kt), 1) AS avg_peak_wind_kt,
  COUNTIF(peak_wind_kt >= 96) AS major_hurricanes,
  ROUND(COUNTIF(peak_wind_kt >= 96) / COUNT(*) * 100, 1) AS pct_major,
  ROUND(SUM(ace), 1) AS total_ace,
  ROUND(SUM(ace) / COUNT(DISTINCT season), 1) AS ace_per_season
FROM `YOUR_PROJECT_ID.hurricane_project.atlantic_storms`
WHERE season >= 1950
GROUP BY decade
ORDER BY decade;


-- Question 2: are storms peaking farther north?
-- Query B: latitude of peak intensity by decade
SELECT
  decade,
  ROUND(AVG(peak_lat), 2) AS avg_peak_lat,
  ROUND(APPROX_QUANTILES(peak_lat, 100)[OFFSET(50)], 2) AS median_peak_lat
FROM `YOUR_PROJECT_ID.hurricane_project.atlantic_storms`
WHERE season >= 1950
GROUP BY decade
ORDER BY decade;


-- Question 3: the severity index, with a rolling trend
-- Query C: yearly ACE with a 10-year rolling average (window function)
WITH yearly AS (
  SELECT season, COUNT(*) AS storms, ROUND(SUM(ace), 1) AS season_ace
  FROM `YOUR_PROJECT_ID.hurricane_project.atlantic_storms`
  WHERE season >= 1950
  GROUP BY season
)
SELECT
  season, storms, season_ace,
  ROUND(AVG(season_ace) OVER (ORDER BY season ROWS BETWEEN 9 PRECEDING AND CURRENT ROW), 1) AS ace_10yr_avg
FROM yearly
ORDER BY season;
