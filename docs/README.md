# Documentation guide

Start with the [executive summary](executive_summary.md) for the decisions and evidence, or read the [13-page handbook](../output/pdf/Sarawak-Handbook.pdf) offline. The December 2026 download covers different periods for each source. The latest state water observation is 2024.

| What you want to do | Where to go |
|---|---|
| Explore one month or download a selection | [Dashboard guide](dashboard.md) |
| Set up a fresh copy | [Windows, macOS and Linux instructions](../README.md#quickstart) |
| Understand the units, source conventions and calculations | [Methods and worked examples](methods.md) |
| Find a field or choose an export | [Data dictionary and report catalogue](dictionary.md) |
| Explain missing months and unexpected totals | [Quality checks and treatment](quality.md) |
| Recheck the evidence | [Read-only SQL](audit.sql) and [source hashes](../reports/manifest.json) |
| Refresh the data, resolve errors or package a release | [Operations runbook](operations.md) |
| Review attribution and coverage | [Source register](../README.md#sources-and-scope) |

## Documentation maintenance

The Markdown guides are the editable source. When a dataset changes, update the dates, counts, assumptions and examples alongside the affected code. Check the exact chapter headings used by [the PDF builder](handbook.py) before renaming a section. The PDF includes a selection of the README and the six topical guides. Use the repository for executable SQL and Git commands.

Build the PDF from the repository root with Python 3.12. ReportLab is an optional documentation dependency. The application runs without it.

```bash
python -m pip install reportlab==4.4.9
python -m docs.handbook
```

Open the PDF, check page breaks, links and chart labels, then verify that the report catalogue matches the release. Use `python -m docs.audit` after the warehouse build. The [verification commands](operations.md#verification-and-audit) cover the application and documentation examples.

## Release history

- **15 December 2026** — Added the handbook, field definitions, walkthroughs, audit queries and maintenance procedures. The documentation uses the existing 11-file snapshot. Data and analytical formulas are unchanged.
- **Initial project** — Created the Python pipeline, DuckDB views, Streamlit dashboard, report exports and automated tests. The [release manifest](../reports/manifest.json) records the individual download times.
