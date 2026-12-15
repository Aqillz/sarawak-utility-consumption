"""Normalize the inspected Sarawak workbooks without pooling publishers."""

import calendar
import json
import logging
import re
from datetime import date
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.worksheet.worksheet import Worksheet
from src.ingest import RAW, CLEAN, SOURCES, validate

DIVISIONS = {"Kuching", "Sibu", "Miri", "Bintulu", "Limbang"}
CATEGORIES = {
    "domestic",
    "domestic_commercial",
    "commercial",
    "industrial",
    "special_commercial",
    "processed",
    "standpipes",
    "other",
    "tg_manis_jbalb",
    "total",
}


def key(value: object) -> str:
    return (
        re.sub("[^a-z0-9]+", "_", str(value or "").lower())
        .strip("_")
        .removesuffix("_consumption")
    )


def measure(frame: pd.DataFrame, column: str) -> pd.DataFrame:
    """Keep the source text alongside its numeric interpretation and quality flag."""
    raw = frame.pop("raw").astype("string").str.strip()
    frame["raw"] = raw
    v = pd.to_numeric(raw.str.replace(",", "", regex=False), errors="coerce")
    frame[column] = v
    frame["flag"] = "ok"
    frame.loc[v.eq(0), "flag"] = "zero"
    frame.loc[v.lt(0), "flag"] = "negative"
    frame.loc[v.isna(), "flag"] = "invalid"
    frame.loc[raw.isna() | raw.str.lower().isin(["", "n/a", "na", "-"]), "flag"] = (
        "missing"
    )
    return frame


def water_sheet(sheet: Worksheet, source: str) -> pd.DataFrame:
    """Find the header, expand explicit merged keys and unpivot volume columns."""
    rows = [list(r) for r in sheet.values]
    header = next(
        i for i, r in enumerate(rows) if {"month", "total"} <= set(map(key, r))
    )
    fields = ["other" if key(v) == "others" else key(v) for v in rows[header]]
    if len(fields) != len(set(fields)):
        raise ValueError("Duplicate normalized column")
    for area in sheet.merged_cells.ranges:
        if (
            area.min_col == area.max_col
            and area.min_row > header + 1
            and fields[area.min_col - 1] in {"month", "division", "year"}
        ):
            for i in range(area.min_row, area.max_row):
                rows[i][area.min_col - 1] = rows[area.min_row - 1][area.min_col - 1]
    records = []
    for row in rows[header + 1 :]:
        d = dict(zip(fields, row))
        month = d.get("month")
        if key(month) == "total" or (
            not month and not d.get("division") and d.get("total") is None
        ):
            continue
        division = (
            key(d.pop("division", "Kuching" if source == "tariff" else ""))
            .removeprefix("bahagian_")
            .removesuffix("_division")
            .title()
        )
        if division not in DIVISIONS:
            raise ValueError(f"Unexpected division {division!r}")
        year = d.pop("year", 2017 if source == "tariff" else None)
        d.pop("month")
        period = (
            date(month.year, month.month, 1)
            if isinstance(month, date)
            else date(
                int(year),
                list(calendar.month_abbr).index(str(month).strip()[:3].title()),
                1,
            )
        )
        for cat, value in d.items():
            if cat not in CATEGORIES:
                raise ValueError(f"Unmapped category {cat!r}")
            records.append((source, division, period, cat, value))
    return measure(
        pd.DataFrame(
            records, columns=["source", "division", "period", "category", "raw"]
        ),
        "m3",
    )


def electricity(path: Path) -> pd.DataFrame:
    """Keep the half-year column distinct from annual observations."""
    rows = list(load_workbook(path, data_only=True).active.values)
    i = next(i for i, r in enumerate(rows) if key(r[0]) == "particulars")
    records = []
    for col, label in enumerate(rows[i][1:], 1):
        year = int(str(label)[:4])
        months = 6 if "june" in str(label).lower() else 12
        for offset, kind in [(1, "generated"), (2, "consumed")]:
            records.append((year, months, kind, rows[i + offset][col]))
    return measure(
        pd.DataFrame(records, columns=["year", "months", "metric", "raw"]), "gwh"
    )


def main() -> None:
    CLEAN.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((RAW / "manifest.json").read_text())
    hashes = {r["file"]: r["sha256"] for r in manifest}
    sheets = []
    for name in SOURCES:
        path = RAW / name
        if validate(name, path.read_bytes()) != hashes[name]:
            raise ValueError(f"Checksum mismatch for {name}")
        if name.endswith(".xlsx") and name != "power.xlsx":
            source = re.sub(r"\d", "", path.stem)
            sheets.extend(
                water_sheet(s, source) for s in load_workbook(path, data_only=True)
            )
    water = pd.concat(sheets, ignore_index=True)
    national = pd.read_csv(RAW / "water.csv", dtype=str, keep_default_na=False).rename(
        columns={"value": "raw"}
    )
    national["date"] = pd.to_datetime(national.date)
    national["state"] = national.state.str.strip()
    national["sector"] = national.sector.str.strip().str.lower()
    if not national.date.dt.strftime("%m%d").eq("0101").all():
        raise ValueError("Recheck national frequency")
    for name, frame, keys in [
        ("water", water, ["source", "division", "period", "category"]),
        ("baseline", measure(national, "mld"), ["state", "sector", "date"]),
        ("power", electricity(RAW / "power.xlsx"), ["year", "metric"]),
    ]:
        if frame[keys].isna().any().any() or frame.duplicated(keys).any():
            raise ValueError(f"Missing or duplicate {name} keys")
        logging.info("%s %s", name, frame.flag.value_counts().to_dict())
        frame.to_csv(CLEAN / f"{name}.csv", index=False)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
