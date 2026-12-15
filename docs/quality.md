# Quality checks and release record

**Snapshot taken 15 December 2026.** The checks below distinguish expected coverage limits from unexplained discrepancies. They describe this release and should be reassessed after a source change.

## Findings and treatment

| Check | Evidence and handling |
|---|---|
| Coverage | Ministry has 105 division-months, Sibu has 82 and Kuching has 12. The ministry lacks October–December 2018 for all five divisions. Sibu lacks November–December 2019. No rows were filled in. |
| Cell flags | Of 1,603 water cells, 1,362 are positive, 231 are explicit zeros and ten are missing. None are negative or invalid. All 660 baseline and eight power entries are positive. Preserve zeros because the files do not distinguish no demand from inapplicable classes. |
| Missing category | All ten missing cells are Tg. Manis in January–October 2023. November and December contribute 499,117 m³. A zero monthly gap cannot prove that every component was measured. |
| Total discrepancies | For Bintulu, Miri and Limbang in 2017, all 36 gaps equal the negative of domestic volume. The combined shortfall is 41,818,237 m³. Keep both series and use category sums for the main ranking. The cause requires publisher confirmation. |
| Sibu differences | October and November 2018 published totals exceed component sums by 43,374 and 43,405 m³. The ministry coverage ends before these months. No adjustment was applied. |
| Overlap | All 33 matching board and ministry totals agree. Agreement on totals does not establish agreement for every category. |
| Electricity | The 2023 consumption drop warrants a source review. Keep the supplied value. Exclude the 2025 half-year from annual comparisons. |

## What the tests cover

[Ingestion tests](../tests/test_pipeline.py) check approved source hosts, file count and CSV validation. [Analysis tests](../tests/test_analysis.py) exercise value flags, merged keys, category mapping, incomplete years, SQL calculations and released totals. The local database adds checks for positive accepted values, the gap count and the overlap count.

The offline [CI workflow](../.github/workflows/ci.yml) runs on pushes and pull requests. It uses synthetic sheets and committed reports. It does not download government files or run the local warehouse test without a database. The [runbook](operations.md) covers refresh and recovery.

## Investigate a change

Use the [audit queries](audit.sql) to inspect source coverage, flag counts, domestic-sized gaps and overlap differences. For a new discrepancy, capture the source file, sheet, month, division and category. Verify the workbook values and units, then compare the clean rows with the warehouse result. Record the explanation or outstanding question in the executive summary before changing a test expectation.
