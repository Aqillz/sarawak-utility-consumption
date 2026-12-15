# Data flow and methods

The analysis separates three questions. How does Sarawak compare with Malaysia? Which divisions and account classes drive reported volume? Do the published totals agree with the details? Electricity provides context where annual records overlap.

## From source to report

| Stage | Inputs, outputs and checks |
|---|---|
| Download | [Ingest](../src/ingest.py) reads [11 source URLs](../sources.json). Each validated download replaces its local copy. A successful batch writes a manifest with file, URL, SHA-256 and UTC retrieval time. |
| Normalize | [Transform](../src/transform.py) verifies hashes, finds water headers containing Month and Total, expands vertical merges in key columns and reshapes each category into a row. It rejects duplicate keys and unfamiliar division or category names. |
| Model | [Warehouse](../src/warehouse.py) reads three clean CSVs into DuckDB. [Eight SQL views](../src/views.sql) preserve source identity. The new database replaces the previous file after the build closes. |
| Publish locally | [Report](../src/report.py) exports eight views and three filtered tables, two charts and the manifest. The [dashboard](../app.py) queries the warehouse directly, so regenerate the reports after a rebuild. |

## Source conventions

The ministry workbook uses different header positions for its two sheets. Sibu uses Excel dates through 2019 and separate year and month fields later. The parser reads three-letter English month prefixes and normalizes case, whitespace and punctuation. It removes a leading Bahagian or trailing Division. The Kuching tariff sheet lacks year and division, so the parser supplies Kuching and 2017 from the catalogue.

Electricity uses the active sheet. The two rows below Particulars represent generation and consumption in that order. A header containing June means six months. Review that assumption whenever the layout changes. The national CSV uses January 1 to label annual observations. A different date pattern stops transformation.

## Comparing like periods

The ministry provides the five-division comparison. The two boards supply separate series and overlap checks. Joining on division and month yields 21 Sibu and 12 Kuching matches. Combining all three sources would count the same areas twice.

The state benchmark includes LAKU, Sibu Water Board, Kuching Water Board and JBALB. Operator boundaries and tariff definitions can differ. Keep mixed domestic/commercial accounts separate. The state series cannot resolve individual operators or monthly seasonality. Review the [source register](../README.md#sources-and-scope) before extending the comparison.

## Measure definitions

| Measure | Rule |
|---|---|
| Monthly daily rate | Published m³ ÷ calendar days in that month ÷ 1,000. One million litres equals 1,000 m³. The Sibu peak is the largest observed monthly rate in each year. The earliest month breaks ties. |
| Annual growth | 100 × (current ÷ previous − 1). Local growth needs 12 valid published totals in each consecutive year. Benchmark growth uses adjacent annual sector totals. |
| Category share | 100 × observed category m³ ÷ all observed component m³ for the same source, division and year. A partial category can still contribute to this denominator. |
| Division share | 100 × division m³ ÷ the five-division sum for the year. Compute separately with components and published totals. The 2018 comparison covers January through September. |
| State comparison | Add domestic and non-domestic MLD for each geography. Divide non-domestic MLD by that sum and multiply by 100. Subtract two percentages to get a percentage point difference. |
| Coverage ratio | Sum the five divisions’ observed components, divide by calendar days in the year and 1,000, then divide by Sarawak MLD and multiply by 100. Requires five divisions with 12 published months each. |

## Worked examples

In 2024, Sarawak recorded 599 domestic and 586 non-domestic MLD. The non-domestic share was 586 ÷ 1,185 × 100 = 49.45%. The national share was 5,077 ÷ 12,611 × 100 = 40.26%. Subtracting the unrounded shares gives a gap of 9.19 percentage points.

For 2017, 261,404,392 m³ ÷ 365 ÷ 1,000 gives 716.18 MLD. Dividing by 871 MLD gives 82.22%. The difference includes scope and classification effects. These datasets cannot establish how much water was lost.

For Sibu in November 2023, (3,436,622 − 260,486) ÷ 30 ÷ 1,000 gives 105.87 MLD when the newly listed Tg. Manis contribution is excluded. This sensitivity calculation leaves the published series unchanged.

## Interpretation limits

The 2017 ranking is historical. The 2019 Sibu peak can only describe ten observed months. Observed daily averages cannot identify peak-hour demand. Three matching full years of electricity and water allow a side-by-side comparison but cannot establish a causal link. See [quality checks](quality.md) for the underlying exceptions.
