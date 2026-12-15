"""Keep documentation links, release counts and worked examples verifiable."""

import csv
import re


from src.ingest import ROOT, REPORTS


def test_relative_links():
    for page in [ROOT / "README.md", *(ROOT / "docs").glob("*.md")]:
        for url in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
            if url.startswith("https://"):
                continue
            path, _, anchor = url.partition("#")
            target = page.parent / path if path else page
            assert target.exists(), (page, url)
            if anchor:
                headings = re.findall(
                    r"^#+ (.+)$", target.read_text(encoding="utf-8"), re.M
                )
                assert anchor in [h.lower().replace(" ", "-") for h in headings], url


def test_report_catalogue():
    content = (ROOT / "docs/dictionary.md").read_text(encoding="utf-8")
    entries = re.findall(r"\(../reports/(\w+\.csv)\) · (\d+)", content)
    assert {name for name, _ in entries} == {p.name for p in REPORTS.glob("*.csv")}
    for name, count in entries:
        with (REPORTS / name).open(encoding="utf-8", newline="") as f:
            assert len(list(csv.DictReader(f))) == int(count), name


def test_walkthroughs():
    with (REPORTS / "monthly.csv").open(encoding="utf-8", newline="") as f:
        records = {
            (r["source"], r["division"], r["period"]): r for r in csv.DictReader(f)
        }
    assert float(records["ministry", "Bintulu", "2017-01-01"]["gap_m3"]) == -1222114
    jan = records["sibu", "Sibu", "2023-01-01"]
    nov = records["sibu", "Sibu", "2023-11-01"]
    assert float(jan["published_m3"]) > float(nov["published_m3"])
    assert round(float(jan["daily_mld"]), 1) == 113.2
    assert round(float(nov["daily_mld"]), 1) == 114.6
