"""Build the reading copy from the repository's fixed Markdown sections."""

import re
from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "output/pdf/Sarawak-Handbook.pdf"
W, H = A4
LEFT = 45
WIDTH = W - 2 * LEFT
INK = "#11364c"
TEAL = "#007872"
MUTED = "#456276"
LINE = "#cddfe3"


def section(name, start="", end=""):
    body = (ROOT / name).read_text(encoding="utf-8")
    if start:
        body = start + body.split(start, 1)[1]
    return body.split(end, 1)[0].strip() if end else body.strip()


def pages():
    summary = "docs/executive_summary.md"
    methods = "docs/methods.md"
    dictionary = "docs/dictionary.md"
    ops = "docs/operations.md"
    yield (
        "Findings",
        "State demand",
        section(summary, end="## Where")
        + """
## Inside this handbook
**01–03**   Demand trends, division comparisons and electricity
**04–05**   Installation and dashboard walkthroughs
**06–08**   Sources, calculations and worked examples
**09–11**   Field definitions, reports and quality checks
**12–13**   Refresh, troubleshooting and release procedures
""",
    )
    yield "Findings", "Five divisions", section(summary, "## Where", "## Sibu")
    yield (
        "Findings",
        "Sibu and electricity",
        section(summary, "## Sibu")
        + """
## Sibu’s highest observed monthly daily rates
| Year | Month and average daily consumption |
|---|---|
| 2017 | January, 104.1 MLD |
| 2018 | April, 102.8 MLD |
| 2019 | February, 111.1 MLD (January through October only) |
| 2020 | June, 113.8 MLD |
| 2021 | March, 110.1 MLD |
| 2022 | January, 115.4 MLD |
| 2023 | November, 114.6 MLD |
""",
    )
    yield (
        "Getting started",
        "Installation",
        section("README.md", "## Quickstart", "## Sources"),
    )
    yield "Getting started", "Dashboard", section("docs/dashboard.md")
    yield (
        "Methods",
        "Sources and scope",
        section("README.md", "## Sources", "## Reproducing")
        + "\n\n"
        + section(methods, "## Source conventions", "## Measure definitions"),
    )
    yield (
        "Methods",
        "Pipeline",
        section(methods, end="## Source conventions")
        + "\n\n"
        + section(methods, "## Measure definitions", "## Worked"),
    )
    yield (
        "Methods",
        "Worked examples",
        section(methods, "## Worked")
        + "\n\n## Reproduce the comparison\n\n"
        + section("README.md", "Run this in DuckDB", "## Git and verification")
        + """
## Expected result
| Division | Category share, published share and months with differences |
|---|---|
| Kuching | 49.3%    /    58.6%    /    0 months |
| Bintulu | 20.1%    /    17.4%    /    12 months |
| Miri | 15.6%    /    7.6%    /    12 months |
| Sibu | 13.1%    /    15.7%    /    0 months |
| Limbang | 1.9%    /    0.7%    /    12 months |
""",
    )
    yield "Reference", "Base tables", section(dictionary, end="## Report catalogue")
    yield "Reference", "Reports", section(dictionary, "## Report catalogue")
    yield "Reference", "Quality checks", section("docs/quality.md")
    yield "Maintenance", "Refresh", section(ops, end="## Troubleshooting")
    yield "Maintenance", "Recovery and release", section(ops, "## Troubleshooting")


def paragraph(text, size, face="Helvetica", color=INK):
    text = escape(text.replace("−", "-"))
    text = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: '<link href="' + m[2] + '" color="#007872">' + m[1] + "</link>"
        if m[2].startswith("https://")
        else m[1],
        text,
    )
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`([^`]+)`", r'<font name="Courier">\1</font>', text)
    return Paragraph(
        text,
        ParagraphStyle(
            "body",
            fontName=face,
            fontSize=size,
            leading=size * 1.36,
            textColor=colors.HexColor(color),
        ),
    )


def elements(body, size):
    code = False
    for line in body.splitlines():
        if line.startswith("```"):
            code = not code
        elif not line.strip() or line.startswith("!["):
            continue
        elif code:
            yield paragraph(line, 9.4, "Courier-Bold", INK), 3
        elif line.startswith("#"):
            yield paragraph(line.lstrip("# "), size + 2.5, "Helvetica-Bold", TEAL), 7
        elif line.startswith("|"):
            if line.startswith("|---"):
                continue
            cells = line.strip("|").split("|")
            header = cells[0].strip() in {
                "Division",
                "Year",
                "Publisher and dataset",
                "Stage",
                "Measure",
                "Table",
                "Code",
                "File and rows",
                "Check",
                "Symptom",
                "Tab",
            }
            row = [
                paragraph(
                    c.strip(),
                    size - 0.8,
                    "Helvetica-Bold" if header or i == 0 else "Helvetica",
                    INK if not header else "#ffffff",
                )
                for i, c in enumerate(cells)
            ]
            table = Table([row], colWidths=[WIDTH * 0.29, WIDTH * 0.71])
            table.setStyle(
                TableStyle(
                    [
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        (
                            "BACKGROUND",
                            (0, 0),
                            (-1, -1),
                            colors.HexColor(INK if header else "#eff6f6"),
                        ),
                        ("TOPPADDING", (0, 0), (-1, -1), 6),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                    ]
                )
            )
            yield table, 2
        else:
            yield paragraph(line, size), 10


def draw_page(c, num, group, title, body):
    c.bookmarkPage(str(num))
    c.addOutlineEntry(title, str(num))
    c.setFillColor(colors.HexColor(TEAL))
    c.rect(LEFT, H - 44, 30, 4, fill=1, stroke=0)
    c.setFont("Helvetica-Bold", 9)
    c.drawString(LEFT + 40, H - 45, "SARAWAK    /    WATER AND UTILITIES")
    c.drawRightString(W - LEFT, H - 45, group.upper())
    c.setFillColor(colors.HexColor(INK))
    c.setFont("Helvetica-Bold", 26)
    c.drawString(LEFT, H - 90, title)
    y = H - 112
    if num in (1, 2):
        chart = "benchmark" if num == 1 else "divisions"
        y -= WIDTH * 0.54
        c.drawImage(str(ROOT / f"reports/{chart}.png"), LEFT, y, WIDTH, WIDTH * 0.54)
        y -= 14
    if num in (4, 5, 6, 7, 8, 9, 10, 11, 12):
        body = body.split("\n", 1)[1]
    for scale in range(120, 84, -2):
        items = list(elements(body, scale / 10))
        heights = [item.wrap(WIDTH, H)[1] for item, _ in items]
        if sum(heights) + sum(gap for _, gap in items) < y - 55:
            break
    else:
        raise ValueError(f"Split long chapter: {title}")
    for (item, gap), height in zip(items, heights):
        y -= height
        item.drawOn(c, LEFT, y)
        y -= gap
    c.setStrokeColor(colors.HexColor(LINE))
    c.line(LEFT, 46, W - LEFT, 46)
    c.setFillColor(colors.HexColor(MUTED))
    c.setFont("Helvetica", 9)
    c.drawString(LEFT, 29, "Project handbook    /    15 December 2026 snapshot")
    c.drawRightString(W - LEFT, 29, f"{num:02d}")
    print(num, title, scale / 10, round(y))
    c.showPage()


def main():
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    c = Canvas(str(TARGET), pagesize=A4, invariant=1)
    c.setTitle("Sarawak Utility & Water Consumption Analysis | Project handbook")
    c.setAuthor("Sarawak Utility & Water Consumption Analysis")
    for num, chapter in enumerate(pages(), 1):
        draw_page(c, num, *chapter)
    c.save()


if __name__ == "__main__":
    main()
