-- 02_clean_storms.sql
-- One row per North Atlantic tropical storm (peak winds of 34 kt or more)
WITH obs AS (
  SELECT
    sid,
    SAFE_CAST(season AS INT64) AS season,
    name,
    iso_time,
    latitude,
    longitude,
    usa_wind,
    NULLIF(usa_pressure, 0) AS usa_pressure,
    usa_sshs,
    dist2land
  FROM `bigquery-public-data.noaa_hurricanes.hurricanes`
  WHERE basin = 'NA'
    AND usa_wind IS NOT NULL
    AND usa_wind > 0
),
storms AS (
  SELECT
    sid,
    ANY_VALUE(season) AS season,
    ANY_VALUE(name) AS name,
    MIN(iso_time) AS first_obs,
    MAX(usa_wind) AS peak_wind_kt,
    MIN(usa_pressure) AS min_pressure_mb,
    MAX(usa_sshs) AS max_category,
    MIN(dist2land) AS min_dist_to_land_km,
    -- location of the strongest observation
    ARRAY_AGG(STRUCT(latitude, longitude) ORDER BY usa_wind DESC, iso_time LIMIT 1)[OFFSET(0)] AS peak_point,
    -- ACE: sum of squared winds at 6-hourly times while at tropical storm strength, divided by 10,000
    ROUND(SUM(IF(usa_wind >= 34
                 AND MOD(EXTRACT(HOUR FROM iso_time), 6) = 0
                 AND EXTRACT(MINUTE FROM iso_time) = 0,
                 POW(usa_wind, 2), 0)) / 10000, 2) AS ace
  FROM obs
  GROUP BY sid
)
SELECT
  sid, season, name, first_obs,
  CAST(FLOOR(season / 10) * 10 AS INT64) AS decade,
  peak_wind_kt, min_pressure_mb, max_category, min_dist_to_land_km,
  peak_point.latitude AS peak_lat,
  peak_point.longitude AS peak_lon,
  ace
FROM storms
WHERE peak_wind_kt >= 34
ORDER BY season, first_obs;
