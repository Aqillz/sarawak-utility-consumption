-- Preserve both definitions. The ministry's 2017 totals sometimes exclude domestic.
CREATE OR REPLACE VIEW monthly AS
WITH sums AS (
 SELECT source, division, period, year(period) AS yr,
        max(m3) FILTER (category='total' AND flag='ok') AS published_m3,
        sum(m3) FILTER (category!='total' AND flag IN ('ok','zero')) AS components_m3,
        count(*) FILTER (flag NOT IN ('ok','zero')) AS flagged_cells
 FROM water GROUP BY ALL
)
SELECT *, published_m3-components_m3 AS gap_m3,
       published_m3 / day(last_day(period)) / 1000 AS daily_mld
FROM sums;

CREATE OR REPLACE VIEW annual AS
WITH a AS (
 SELECT source,division,yr,count(published_m3) AS months,
        sum(published_m3) AS published_m3, sum(components_m3) AS components_m3,
        count(*) FILTER (gap_m3 != 0) AS disagreements
 FROM monthly GROUP BY ALL
)
SELECT a.*, CASE WHEN a.months=12 AND b.months=12
 THEN 100*(a.published_m3/b.published_m3-1) END AS published_yoy_pct
FROM a LEFT JOIN a b ON a.source=b.source AND a.division=b.division AND a.yr=b.yr+1;

CREATE OR REPLACE VIEW division_share AS
SELECT *,100*components_m3/sum(components_m3) OVER (PARTITION BY yr) AS share_pct,
         100*published_m3/sum(published_m3) OVER (PARTITION BY yr) AS published_share_pct
FROM annual WHERE source='ministry';

CREATE OR REPLACE VIEW category_mix AS
WITH c AS (
 SELECT source, division, year(period) AS yr, category,
        sum(m3) FILTER (flag IN ('ok','zero')) AS observed_m3,
        count(*) FILTER (flag IN ('ok','zero')) AS observed_months
 FROM water WHERE category!='total' GROUP BY ALL
)
SELECT *,100*observed_m3/nullif(sum(observed_m3) OVER (PARTITION BY source,division,yr),0) AS share_pct
FROM c;

CREATE OR REPLACE VIEW benchmark AS
WITH b AS (
 SELECT state,year(date) AS yr,
 max(mld) FILTER (sector='domestic') AS domestic,
 max(mld) FILTER (sector='nondomestic') AS nondomestic
 FROM baseline WHERE state IN ('Malaysia','Sarawak') AND flag='ok' GROUP BY ALL
), t AS (
 SELECT *, domestic+nondomestic AS total_mld,
 100*nondomestic/(domestic+nondomestic) AS nondomestic_pct FROM b
)
SELECT t.*,100*(t.total_mld/p.total_mld-1) AS yoy_pct FROM t
LEFT JOIN t p ON t.state=p.state AND t.yr=p.yr+1;

-- Only compare complete five-division years to the annual state rate.
CREATE OR REPLACE VIEW reconciliation AS
WITH d AS (
 SELECT yr,min(months) AS months, count(*) AS divisions,
 sum(components_m3) AS observed_m3,
 CASE WHEN min(months)=12 AND count(*)=5 THEN
 sum(components_m3)/1000/(make_date(yr+1,1,1)-make_date(yr,1,1)) END AS covered_mld
 FROM division_share GROUP BY yr
)
SELECT d.*,total_mld AS sarawak_mld,100*covered_mld/total_mld AS ratio_pct
FROM d LEFT JOIN benchmark b ON d.yr=b.yr AND b.state='Sarawak';

CREATE OR REPLACE VIEW crosscheck AS
SELECT o.source,o.division,o.period,o.published_m3 AS operator_m3,
 m.published_m3 AS ministry_m3,o.published_m3-m.published_m3 AS difference_m3
FROM monthly o JOIN monthly m USING(division,period)
WHERE o.source!='ministry' AND m.source='ministry';

CREATE OR REPLACE VIEW utilities AS
SELECT p.year,p.months,p.generated_gwh,p.consumed_gwh,b.total_mld AS water_mld
FROM (SELECT year,months,max(gwh) FILTER (metric='generated') AS generated_gwh,
max(gwh) FILTER (metric='consumed') AS consumed_gwh FROM power WHERE flag='ok' GROUP BY ALL) p
LEFT JOIN benchmark b ON p.year=b.yr AND p.months=12 AND b.state='Sarawak';
