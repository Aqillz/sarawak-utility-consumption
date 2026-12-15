# Runbook for maintainers

## Install or reproduce a release

Use Python 3.12 and the [quickstart](../README.md#quickstart) from the repository root. The source ZIP contains code and reports. Extract it first. The virtual environment, downloaded workbooks, clean tables and local database are excluded. A first build requires internet access. No API key is needed.

If an archived copy of the 11 raw files and their matching manifest is available, place them in `data/raw/` and start at transform. Running ingest again retrieves current versions. The manifest verifies file identity but cannot recover an earlier version from a changed URL.

## Refresh safely

1. Stop Streamlit and close other database connections. Check `git status --short` in a Git checkout. Preserve a dated copy of the current data directory and reports outside the working tree. A new ingestion replaces files one by one.
2. Check publisher pages for additional years, changed definitions and revised units. The URL list is fixed. A new year may require a new entry, a parser change and updated source-count tests.
3. Run ingest. Before running report, compare the new file names and hashes with the previous report manifest using the PowerShell below. No output means all names and hashes match. Retrieval timestamps normally differ.

```powershell
$old = Get-Content reports/manifest.json -Raw | ConvertFrom-Json
$new = Get-Content data/raw/manifest.json -Raw | ConvertFrom-Json
Compare-Object $old $new -Property file,sha256
```

4. Inspect changed workbooks for shifted headers, new categories, changed electricity row order or a different partial-year label. Confirm annual dates in the national CSV. Then run transform, warehouse and report in order.
5. Run the verification commands below. Reconcile changed counts and missing months against [quality checks](quality.md). Repeat both [dashboard walkthroughs](dashboard.md). Review the executive summary, captions, charts and handbook before release.

## Verification and audit

Run from the project root with the virtual environment active. On Windows PowerShell activate with `.\.venv\Scripts\Activate.ps1` or use the explicit executable paths in the README. The bundled SQL is read-only.

```bash
python -m pip check
python -m pytest -q
ruff check .
ruff format --check .
python -m docs.audit
```

The documented build has ten tests with a local warehouse. Without that file the offline run skips one integration test. A new count is a reason to investigate before revising the expected snapshot.

## Troubleshooting and recovery

| Symptom | Response |
|---|---|
| Missing Python or module | Confirm Python 3.12 and install requirements using the interpreter that runs the app. Use python in place of py -3.12 only if it selects 3.12. |
| Network, certificate or portal error | Check the source URL and trusted certificate configuration. Retry the full ingest once accessible. A failed batch may have replaced only some files. |
| Missing manifest or checksum mismatch | Restore a complete matching snapshot or rerun ingest. Editing the digest would hide a mismatched input. |
| Unmapped category or date error | Open the original sheet and compare the header, merge ranges and units with the parser. Add a small regression test before accepting a changed format. |
| Missing database or file in use | Stop the dashboard and close database clients. Run transform, warehouse and report from the project root. Restart the app. |
| App differs from CSV | Confirm the project folder and filters. The app reads DuckDB while CSV files come from the last report run. Rebuild both from the same snapshot. |
| Unexpected test change | Compare manifests, run the audit queries and inspect changed rows. Restore the prior complete raw snapshot and rerun from transform if the change cannot be explained. |

## Handoff and publication

Keep the [source attribution](../README.md#sources-and-scope) with derived outputs. Review staged changes with `git diff --cached --stat` and `git diff --cached --check`. Check that no raw workbooks, local paths, credentials or databases are included. Record the data date, code revision and unresolved exceptions.

Use the [Git instructions](../README.md#git-and-verification) when publishing to an authorized repository. Check the remote and branch before pushing. Verify the hosted workflow after publication. A local test result does not establish a hosted CI result.

To package the committed project without local files, run this in a Git checkout after committing the reviewed changes.

```bash
git archive --format=zip --prefix=Sarawak-Utilities/ -o Sarawak-Utilities.zip HEAD
python -m zipfile -t Sarawak-Utilities.zip
```

The PDF is a reading copy. The editable guides, audit SQL, source register and release checks live in the repository. See [documentation maintenance](README.md) for the rebuild command.
