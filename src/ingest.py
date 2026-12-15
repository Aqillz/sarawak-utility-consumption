"""Download verified source files and record an audit manifest."""

import csv
import hashlib
import json
import logging
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile
from io import BytesIO

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
CLEAN = ROOT / "data/clean"
DB = ROOT / "data/warehouse/utilities.duckdb"
REPORTS = ROOT / "reports"
SOURCES = json.loads((ROOT / "sources.json").read_text())


def validate(name: str, content: bytes) -> str:
    """Reject error pages, corrupted archives and unexpected CSV schemas."""
    if name.endswith(".xlsx"):
        with ZipFile(BytesIO(content)) as archive:
            if "xl/workbook.xml" not in archive.namelist() or archive.testzip():
                raise ValueError(name)
    else:
        rows = content.decode("utf-8-sig").splitlines()
        if len(rows) < 2 or set(next(csv.reader(rows))) != {
            "date",
            "state",
            "sector",
            "value",
        }:
            raise ValueError("Unexpected national CSV")
    return hashlib.sha256(content).hexdigest()


def fetch(name: str) -> dict[str, str]:
    """Validate before replacing any prior local snapshot."""
    url = SOURCES[name]
    with urlopen(url, timeout=90) as response:
        data = response.read()
    digest = validate(name, data)
    path = RAW / name
    temp = path.with_suffix(".part")
    temp.write_bytes(data)
    temp.replace(path)
    logging.info("Fetched %s %s", name, digest)
    return dict(
        file=name,
        url=url,
        sha256=digest,
        pulled_utc=datetime.now(timezone.utc).isoformat(),
    )


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        records = list(pool.map(fetch, SOURCES))
    (RAW / "manifest.json").write_text(json.dumps(records, indent=2))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
