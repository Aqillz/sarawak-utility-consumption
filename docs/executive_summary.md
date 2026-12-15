# Sarawak water demand and utility planning

**Sarawak used 1,185 million litres per day in 2024, down 0.9% from 2023.** The small net decline hides two different changes. Domestic demand fell by 25 MLD to 599, while non-domestic demand rose by 14 MLD to 586. National demand grew 3.1% over the same period. [Annual comparison](../reports/benchmark.csv)

![Annual sector mix](../reports/benchmark.png)

Non-domestic accounts represented **49.5%** of state consumption against **40.3%** nationally, a 9.2 percentage point gap. Capacity planners should track these sectors separately. Applying a single national growth rate would miss both the local decline and the rising demand from non-domestic accounts.

## Where to investigate demand

![Five-division water use](../reports/divisions.png)

The most recent full year in the five-division file is **2017**. Kuching recorded 40.38 million m³ in the commercial category. Bintulu recorded 25.37 million m³ in industrial use, about 48% of its observed volume. Start with commercial account reviews in Kuching and industrial demand profiles in Bintulu. Obtain updated meter records before using these historical rankings for investment. Mixed domestic/commercial accounts remain separate. [Category mix](../reports/category_mix.csv)

**The denominator changes the result.** In all 36 monthly records for Bintulu, Miri and Limbang in 2017, published totals fall short of category sums by exactly the domestic volume. Using published totals gives Kuching a 58.6% share and puts Sibu ahead of Miri. Summing reported categories consistently gives Kuching 49.3% and places Miri third. Ask the publisher to verify the total definition. Both calculations are retained in [division shares](../reports/division_share.csv).

The five divisions together recorded 261.40 million m³ using the category method, or 716.2 MLD. That is 82.2% of the statewide 871 MLD. Coverage and classifications differ, so the remainder cannot be attributed to leakage. The ministry series ends in September 2018. The [comparison](../reports/reconciliation.csv) leaves that year's full-year ratio blank.

## Sibu demand peaks and reporting changes

Sibu reported **37.56 million m³ in 2023**, up 1.6%. The newly listed Tg. Manis (JBALB) category contributes 499,117 m³ in November and December, equivalent to about 84% of the annual increase. The first ten cells are marked N/A. Confirm the service boundary and reporting change before treating the increase as underlying growth. [Annual volumes](../reports/annual.csv) and [exceptions](../reports/exceptions.csv)

January had the highest monthly volume in 2023, but November led after adjusting for month length at 114.6 MLD. Removing the recorded Tg. Manis contribution from November for a sensitivity check lowers it to 105.9 MLD. Peaks vary across years, and 2019 stops in October. Use the [observed peaks](../reports/peaks.csv) to prioritize investigation before setting a fixed seasonal maintenance window.

All 33 overlapping monthly totals from Sibu and Kuching match the ministry file. Sibu's own October and November 2018 totals exceed reported category sums by a combined 86,779 m³. [Operator checks](../reports/crosscheck.csv) and [38 discrepancies](../reports/gaps.csv)

## Electricity context

Reported electricity consumption rose from 25,281.4 GWh in 2023 to 34,546.8 GWh in 2024 while the water rate fell slightly. Check the unusually low 2023 electricity figure against the publisher's methodology before interpreting that rebound. Only three full years overlap. The 2025 electricity column covers January through June, so no annual comparison is calculated. [Utility series](../reports/utilities.csv)

See the [source register and methods](../README.md#sources-and-scope) for attribution, units and coverage.
