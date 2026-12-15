# Using the dashboard

The [executive summary](executive_summary.md) and [reports](../reports) work offline with no installation. The Streamlit dashboard reads the bundled CSV reports without a database. The [setup guide](../README.md#quickstart) builds it from the official sources.

## Open and close

On the prepared Windows computer, double-click **Open Dashboard.cmd** in the project folder. Keep the terminal open. If the browser does not open automatically, use the local URL printed there. Press **Ctrl+C** in that terminal when finished. Stop the app before rebuilding the database.

## Read the four tabs

| Tab | What to look for |
|---|---|
| State comparison | The latest Sarawak cards show million litres per day (MLD). The chart shows the non-domestic percentage of each geography’s total. Hover to compare the same year. |
| Divisions | Compare five divisions using either category sums or published totals. |
| Monthly records | Choose Source, Division, Year and Category in that order. Earlier choices change the options that follow. Each bar shows a monthly volume in cubic metres. |
| Electricity | Read the months column before comparing GWh. The 2025 row covers January through June, so the annual water field is blank. |

## Walkthrough 1 • Explain the November peak

1. Select **Monthly records**, **Sibu Water Board**, **Sibu**, **2023**, **total**. January leads in volume with 3,507,816 m³. November has 3,436,622 m³.
2. Compare those values after dividing by days in the month and 1,000. January averages 113.2 MLD and November 114.6 MLD. Check [observed peaks](../reports/peaks.csv).
3. Change Category to **tg_manis_jbalb**. Only November and December have numbers. Treat January through October as unknown. A blank bar alone cannot distinguish missing data from zero. Check the flag column.
4. Select **Download selection**. The file `water_selection.csv` contains the filtered records with source, division, period, category, m3 and flag. Rename the file before saving another comparison.

## Walkthrough 2 • Investigate a warning

Choose **Ministry · five divisions**, **Bintulu**, **2017**, **total**. The warning applies to the division and year across categories. Scroll below the records to see the gap table. January’s published total is 3,242,104 m³. Its categories sum to 4,464,218 m³. The difference is −1,222,114 m³. Switching to **domestic** reveals that exact volume.

Use [division shares](../reports/division_share.csv) for both denominators. Adding the total row to the category rows double-counts demand. The tab filters apply only to monthly records.
