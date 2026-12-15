"""Test the public app from a folder containing only the release CSV files."""

import shutil
from streamlit.testing.v1 import AppTest
from src.ingest import ROOT, REPORTS


def test_cloud_snapshot(tmp_path):
    shutil.copy(ROOT / "app.py", tmp_path)
    (tmp_path / "reports").mkdir()
    for f in REPORTS.glob("*.csv"):
        shutil.copy(f, tmp_path / "reports")
    app = AppTest.from_file(str(tmp_path / "app.py"), default_timeout=60).run()
    assert not app.exception
    assert [m.value for m in app.metric] == ["1,185", "599", "586"]
    assert len(app.tabs) == 4
    source = next(s for s in app.selectbox if s.label == "Source")
    source.select("sibu").run()
    category = next(s for s in app.selectbox if s.label == "Category")
    category.select("tg_manis_jbalb").run()
    assert not app.exception
    assert any("2 of 12 months" in c.value for c in app.caption)
