# Data dictionary

The warehouse is `data/warehouse/utilities.duckdb`. The three tables have matching CSVs in `data/clean/`. Each key identifies one record. Counts refer to the 15 December 2026 download.

## Base tables

| Table | Unique key and measures |
|---|---|
| water · 1,603 rows | source + division + period + category. The first of the month labels the whole month. m3 is volume in cubic metres. |
| baseline · 660 rows | state + sector + date. The date labels a calendar year. mld is the annual average daily rate in million litres per day. The state field includes the Malaysia aggregate. |
| power · 8 rows | year + metric. The metric is generated or consumed. months is the covered duration. gwh is energy in gigawatt-hours. One million kWh equals one GWh. |

Dates use YYYY-MM-DD. Year, duration and count fields are integers. Measures and percentages are numeric. Names, category codes and flags are labels. All tables retain a trimmed source value in **raw** before numeric conversion. DuckDB may infer a numeric type from a fully numeric column. Use the source file to inspect exact formatting.

**source** is ministry for the five-division file, sibu for Sibu Water Board and tariff for Kuching Water Board. **division** is Bintulu, Kuching, Limbang, Miri or Sibu. **sector** is domestic or nondomestic in the national file.

## Category codes

| Code | Meaning |
|---|---|
| domestic | Domestic consumption |
| domestic_commercial | Mixed tariff kept as its own class |
| commercial | Commercial class excluding special commercial |
| industrial | Industrial consumption |
| special_commercial | Separate special commercial class |
| processed | Processed consumption as labelled by the publisher |
| standpipes | Standpipe consumption |
| other | Other and Others combined under one spelling |
| tg_manis_jbalb | Separate Tg. Manis entry in the 2023 Sibu file |
| total | Publisher’s aggregate, excluded from component sums |

**flag** is ok for a positive parsed value, zero for an explicit zero, negative for a value below zero, missing for a blank, N/A, NA or dash, and invalid for other unparseable entries. A category absent from the sheet creates no row. See [quality checks](quality.md).

## Report catalogue

Each linked CSV contains a header. Row counts exclude the header. Blank results mean a value was unavailable or the comparison did not qualify. Percentage fields are on a 0–100 scale for shares. Growth rates may be negative.

| File and rows | Record and field definitions |
|---|---|
| [monthly](../reports/monthly.csv) · 199 | One source, division and period. yr is the calendar year. published_m3 is the positive total. components_m3 sums observed non-negative categories. gap_m3 is published minus components. flagged_cells counts flags other than ok and zero. daily_mld uses the published total. |
| [annual](../reports/annual.csv) · 18 | One source, division and yr. months counts valid published totals. The two m³ columns sum available months. disagreements counts nonzero monthly gaps. published_yoy_pct compares full years. |
| [division_share](../reports/division_share.csv) · 10 | Ministry annual rows plus share_pct based on components and published_share_pct based on totals. The denominator covers all five divisions for that period. |
| [category_mix](../reports/category_mix.csv) · 128 | One source, division, yr and category. observed_m3 sums valid components for this category. observed_months includes explicit zeros. share_pct uses all observed components in that group. |
| [benchmark](../reports/benchmark.csv) · 44 | One state or Malaysia and yr. domestic, nondomestic and total_mld are rates in MLD. nondomestic_pct is the non-domestic share. yoy_pct is annual total growth. |
| [reconciliation](../reports/reconciliation.csv) · 2 | Per yr, months is the shortest division coverage and divisions is the count. observed_m3 sums all components. covered_mld is the full-year rate. sarawak_mld is the state reference. ratio_pct compares the two. |
| [crosscheck](../reports/crosscheck.csv) · 33 | One overlapping source, division and period. difference_m3 equals operator_m3 minus ministry_m3 using both published totals. |
| [utilities](../reports/utilities.csv) · 4 | One year and duration in months. generated_gwh and consumed_gwh are electricity figures. water_mld is the matching full-year Sarawak rate if available. |
| [exceptions](../reports/exceptions.csv) · 241 | Water table rows with a flag other than ok, including recorded zeros. |
| [gaps](../reports/gaps.csv) · 38 | Monthly rows with a nonzero gap_m3. A missing total cannot produce a numeric gap. |
| [peaks](../reports/peaks.csv) · 7 | Monthly rows with Sibu’s highest observed daily_mld for each year. |
| [monthly_categories](../reports/monthly_categories.csv) · 1603 | Monthly category volumes by source and division with quality flags. No source text column is exported. |

The first eight files correspond to SQL views. The last four are [report queries](../src/report.py). The [manifest](../reports/manifest.json) identifies each source by file, url, sha256 and pulled_utc. The benchmark and divisions PNG figures summarize the two main comparisons.
