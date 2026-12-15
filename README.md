# Sarawak Utility & Water Consumption Analysis

## [Open the live Streamlit dashboard ↗](https://sarawak-utility-consumption.streamlit.app/)

Explore state trends, compare five divisions, filter monthly records and download CSVs. No installation or sign-in required.

In 2024, Sarawak's domestic water demand fell by 25 million litres per day and non-domestic demand rose by 14. This project compares the state with Malaysia, examines local demand by category and checks how much the results depend on published totals.

[Project handbook (PDF)](output/pdf/Sarawak-Handbook.pdf) · [Documentation guide](docs/README.md) · [Executive summary](docs/executive_summary.md) · [Dashboard guide](docs/dashboard.md)

For reproducibility, see the [data dictionary](docs/dictionary.md), [methods](docs/methods.md), [quality checks](docs/quality.md), [source manifest](reports/manifest.json) and [maintenance runbook](docs/operations.md).

![Sarawak and national non-domestic water shares](reports/benchmark.png)

## Quickstart

Use Python 3.12 from the repository root. On the prepared Windows workspace, double-click **Open Dashboard.cmd** to explore the bundled reports. Stop the server with Ctrl+C before rebuilding.

If you downloaded a ZIP, extract it and open a terminal in the folder containing requirements.txt. To launch just the dashboard, install requirements and run the Streamlit command without rebuilding any data. The full pipeline downloads the inputs. The bundled charts and tables are available offline. For a fresh Windows checkout, run these commands in PowerShell. No activation or credentials are required.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src.ingest
.\.venv\Scripts\python.exe -m src.transform
.\.venv\Scripts\python.exe -m src.warehouse
.\.venv\Scripts\python.exe -m src.report
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
.\.venv\Scripts\python.exe -m docs.audit
& '.\Open Dashboard.cmd'
```

On macOS or Linux use the following commands.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.ingest
python -m src.transform
python -m src.warehouse
python -m src.report
python -m pytest -q
ruff check .
ruff format --check .
python -m docs.audit
python -m streamlit run app.py
```

## Sources and scope

| Publisher and dataset | Coverage used |
|---|---|
| [Ministry of Utility and Telecommunication Sarawak](https://data.sarawak.gov.my/home/data/dataset/08269c9e-21f9-46d8-979d-54db919fd74c) | Five divisions, Jan 2017–Sep 2018, monthly m³ |
| [Sibu Water Board](https://data.sarawak.gov.my/home/data/dataset/e517eb76-7521-4164-98a0-1546195e1cbf) | Sibu only, 2017–2023, missing Nov–Dec 2019 |
| [Kuching Water Board](https://data.sarawak.gov.my/home/data/dataset/fe930f91-ed09-4801-a868-c9ee69c580bc) | Monthly tariff classes, 2017, m³ |
| [Economic Planning Unit Sarawak and DOSM](https://data.sarawak.gov.my/home/data/dataset/deca6b93-f917-4142-86a4-86f58816828b) | Electricity generated and consumed, 2022–2024 and Jan–Jun 2025, million kWh (GWh) |
| [data.gov.my, Water Consumption by State and Sector](https://data.gov.my/data-catalogue/water_consumption) | Annual rates, 2003–2024, million litres per day (MLD) |

The Sarawak Data catalogue identifies these four workbooks or collections as Creative Commons Attribution. The national dataset uses [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived tables and graphics standardize names, reshape records, convert units and compute shares. Retain attribution when sharing. The Sibu volume unit is interpreted as m³ based on matching ministry records. The state baseline covers LAKU, Sibu Water Board, Kuching Water Board and JBALB. It has no operator column.

## Reproducing the analysis

1. [Ingest](src/ingest.py) reads the 11 URLs in [sources.json](sources.json), validates the downloads and records SHA-256 digests and UTC times in `data/raw/manifest.json`. Compare hashes with the release manifest before regenerating reports. Upstream files may change.
2. [Transform](src/transform.py) checks hashes, locates sheet headers, expands merged key cells and converts category columns to rows. Duplicate keys and unfamiliar categories stop the build. Zero, missing, invalid and negative entries retain flags in `data/clean/`. Nothing is imputed.
3. [Warehouse](src/warehouse.py) creates `data/warehouse/utilities.duckdb`. The water key is source, division, month and category. Keep sources separate. The total row overlaps category rows. Use [monthly](reports/monthly.csv) for published totals and [category mix](reports/category_mix.csv) for observed non-negative components. A gap equals published volume minus components.
4. [Report](src/report.py) exports 12 CSV tables, a manifest and two charts. Growth uses consecutive 12-month periods only. Divide monthly m³ by days in that month and 1,000 to obtain MLD. The five-division comparison requires a full year. The mixed tariff class stays separate from the national two-sector split.
5. [Dashboard](app.py) filters by publisher, division, year and category and exports the selection. The [executive summary](docs/executive_summary.md) interprets the December 2026 snapshot. Review its text and snapshot tests after any source update.

![Consumption by division](reports/divisions.png)

### Example query

Run this in DuckDB against the local warehouse to see how the choice of denominator affects shares.

```sql
SELECT division, round(share_pct, 1) AS category_based_pct,
       round(published_share_pct, 1) AS published_pct, disagreements
FROM division_share WHERE yr = 2017 ORDER BY share_pct DESC;
```

## Git and verification

The [workflow](.github/workflows/ci.yml) runs Ruff and pytest on pushes and pull requests. It tests synthetic worksheets, SQL and committed reports without calling the portals. The extra local integration check runs when the database exists.

The local Git checkout already has commits. A ZIP omits Git history. Only if you are starting a repository from the extracted ZIP, run these commands first.

```powershell
git init -b main
git add .gitattributes .gitignore .env.example README.md docs src tests reports output/pdf .github requirements.txt sources.json app.py "Open Dashboard.cmd"
git diff --cached --stat
git commit -m "Add Sarawak utility analysis and documentation"
```

For a new empty GitHub repository, use the following PowerShell commands after reviewing the tracked files. If origin already exists, verify its URL with `git remote -v` and skip the add command.

```powershell
git status --short
git log --oneline
git ls-files
git branch -M main
$remote = Read-Host "Enter the empty GitHub repository HTTPS URL"
git remote add origin $remote
git push -u origin main
```

For subsequent changes, stage only reviewed project files.

```powershell
git add README.md docs src tests app.py reports output/pdf requirements.txt sources.json .github
git diff --cached --stat
git commit -m "Refresh Sarawak utility analysis"
git push
```

Keep local data, databases, secrets and virtual environments excluded with [.gitignore](.gitignore). Enable secret scanning and push protection in the GitHub repository security settings when available.
