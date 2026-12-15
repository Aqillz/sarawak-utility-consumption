"""Exercise the parsers, production SQL and checked-in snapshot without HTTP."""

from datetime import date
import duckdb
import pandas as pd
import pytest
from openpyxl import Workbook
from src.ingest import REPORTS, DB
from src.transform import DIVISIONS, water_sheet, measure
from src.warehouse import build


def test_quality():
    frame = measure(pd.DataFrame({"raw": ["1,005", 0, -2, None, "N/A", "error"]}), "m3")
    assert frame.m3.iloc[0] == 1005
    assert frame.flag.tolist() == [
        "ok",
        "zero",
        "negative",
        "missing",
        "missing",
        "invalid",
    ]


def test_merged_headers_and_keys():
    sheet = Workbook().active
    sheet.append(["Report"])
    sheet.merge_cells("A1:E1")
    sheet.append(["Year", "Month", " Division ", "Others Consumption", "TOTAL"])
    sheet.append([2017, "Jan", "  sIBu division ", "1,000", 1000])
    sheet.append([None, "February", "Sibu", 0, 0])
    sheet.merge_cells("A3:A4")
    d = water_sheet(sheet, "sibu")
    assert set(d.division) == {"Sibu"}
    assert d.period.iloc[-1] == date(2017, 2, 1)
    assert set(d.category) == {"other", "total"}
    sheet["D2"] = "New tariff"
    with pytest.raises(ValueError, match="Unmapped"):
        water_sheet(sheet, "sibu")


def test_warehouse(tmp_path):
    sheet = Workbook().active
    sheet.append(["Month", "Division", "Domestic", "Total"])
    for year, n in [(2021, 12), (2022, 12), (2023, 9)]:
        for m in range(1, n + 1):
            sheet.append([date(year, m, 1), "Miri", 100, 100 if year == 2021 else 110])
    water_sheet(sheet, "ministry").to_csv(tmp_path / "water.csv", index=False)
    (tmp_path / "baseline.csv").write_text(
        "state,date,sector,mld,flag\nSarawak,2021-01-01,domestic,60,ok\nSarawak,2021-01-01,nondomestic,40,ok\n"
    )
    (tmp_path / "power.csv").write_text(
        "year,months,metric,gwh,flag\n2021,6,generated,80,ok\n"
    )
    db = tmp_path / "test.duckdb"
    build(tmp_path, db)
    with duckdb.connect(str(db), read_only=True) as con:
        assert con.sql(
            "select published_yoy_pct from annual order by yr"
        ).fetchall() == [(None,), (pytest.approx(10),), (None,)]
        assert con.sql("select count(*) from monthly where gap_m3=10").fetchone() == (
            21,
        )
        assert con.sql("select nondomestic_pct from benchmark").fetchone() == (40,)
        assert con.sql("select water_mld from utilities").fetchone() == (None,)


def test_release():
    d = pd.read_csv(REPORTS / "monthly.csv")
    keys = ["source", "period", "division"]
    assert d[keys].notna().all().all() and not d.duplicated(keys).any()
    assert (d.published_m3 > 0).all()
    assert set(d[d.source == "ministry"].division) == DIVISIONS
    shares = pd.read_csv(REPORTS / "division_share.csv").groupby("yr").share_pct.sum()
    assert (shares.sub(100).abs() < 0.0001).all()
    assert pd.read_csv(REPORTS / "crosscheck.csv").difference_m3.eq(0).all()
    rec = pd.read_csv(REPORTS / "reconciliation.csv").set_index("yr")
    assert pd.isna(rec.loc[2018, "covered_mld"])
    assert rec.loc[2017, "covered_mld"] == pytest.approx(261404392 / 365000)


@pytest.mark.skipif(not DB.exists(), reason="Local warehouse integration")
def test_local_data():
    with duckdb.connect(str(DB), read_only=True) as con:
        assert con.sql(
            "select count(*) from water where flag='ok' and (m3<=0 or m3 is null)"
        ).fetchone() == (0,)
        assert con.sql("select count(*) from monthly where gap_m3<>0").fetchone() == (
            38,
        )
        assert con.sql("select count(*) from crosscheck").fetchone() == (33,)
