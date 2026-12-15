-- Run these read-only checks against data/warehouse/utilities.duckdb.
SELECT source, count(*) AS division_months, min(period) AS first_month,
       max(period) AS last_month
FROM monthly GROUP BY source ORDER BY source;

SELECT flag, count(*) AS cells FROM water GROUP BY flag ORDER BY flag;

SELECT source, division, yr, months FROM annual
WHERE months < 12 ORDER BY source, division, yr;

SELECT m.division, count(*) AS affected_months, sum(m.gap_m3) AS total_gap_m3
FROM monthly m JOIN water w USING (source, division, period)
WHERE m.source = 'ministry' AND m.yr = 2017 AND w.category = 'domestic'
  AND m.gap_m3 <> 0 AND m.gap_m3 = -w.m3
GROUP BY m.division ORDER BY m.division;

SELECT source, count(*) AS overlap,
       count(*) FILTER (WHERE difference_m3 <> 0) AS disagreements
FROM crosscheck GROUP BY source ORDER BY source;

SELECT state, yr, total_mld, round(nondomestic_pct, 2) AS share_pct,
       round(yoy_pct, 2) AS growth_pct
FROM benchmark WHERE yr = 2024 ORDER BY state;
