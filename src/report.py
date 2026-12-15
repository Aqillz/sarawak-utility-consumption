"""Export auditable tables and two GitHub-ready figures."""

import logging
from shutil import copyfile
import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from src.ingest import DB, REPORTS, RAW

NAVY = "#12354b"
TEAL = "#007d78"
GOLD = "#ab5019"
QUERIES = {
    "monthly_categories": """SELECT source, division, period, category, m3, flag
        FROM water ORDER BY source, division, period, category""",
    "benchmark": "SELECT * FROM benchmark ORDER BY state,yr",
    "division_share": "SELECT * FROM division_share ORDER BY yr,components_m3 DESC",
    "category_mix": "SELECT * FROM category_mix ORDER BY source,division,yr,category",
    "monthly": "SELECT * FROM monthly ORDER BY source,division,period",
    "annual": "SELECT * FROM annual ORDER BY source,division,yr",
    "reconciliation": "SELECT * FROM reconciliation ORDER BY yr",
    "crosscheck": "SELECT * FROM crosscheck ORDER BY source,period",
    "utilities": "SELECT * FROM utilities ORDER BY year",
    "exceptions": "SELECT * FROM water WHERE flag!='ok' ORDER BY source,division,period,category",
    "gaps": "SELECT * FROM monthly WHERE gap_m3!=0 ORDER BY source,division,period",
    "peaks": """SELECT * FROM monthly WHERE source='sibu'
QUALIFY row_number() OVER (PARTITION BY yr ORDER BY daily_mld DESC,period)=1 ORDER BY yr""",
}


def plot(frame: pd.DataFrame, divisions: bool) -> None:
    fig, ax = plt.subplots(figsize=(10, 5.4))
    fig.subplots_adjust(left=0.14, right=0.91, top=0.76, bottom=0.19)
    if divisions:
        title = "Water use across five divisions"
        subtitle = "2017   /   Million m³   /   Sum of reported usage categories"
        foot = "Sarawak Ministry of Utility and Telecommunication   •   Published totals differ in three divisions."
        d = frame[frame.yr == 2017].sort_values("components_m3")
        bars = ax.barh(
            d.division, d.components_m3 / 1e6, color=[TEAL] * 4 + [NAVY], height=0.62
        )
        ax.bar_label(
            bars,
            labels=[
                f"{v / 1e6:.1f}   ({s:.1f}%)"
                for v, s in zip(d.components_m3, d.share_pct)
            ],
            padding=7,
            color=NAVY,
        )
        ax.set_xlim(0, d.components_m3.max() / 1e6 * 1.22)
        ax.grid(axis="x", color="#dfebec")
        name = "divisions"
    else:
        title = "Non-domestic share of water consumption"
        subtitle = "Annual share of domestic and non-domestic demand combined (%)"
        foot = "Source   /   data.gov.my, Water Consumption by State and Sector"
        for state, color in [("Sarawak", TEAL), ("Malaysia", GOLD)]:
            d = frame[frame.state == state]
            ax.plot(d.yr, d.nondomestic_pct, color=color, lw=2.7, label=state)
            y = d.nondomestic_pct.iloc[-1]
            ax.scatter(d.yr.max(), y, color=color)
            ax.annotate(
                f"{y:.1f}%",
                (d.yr.max(), y),
                xytext=(9, -4),
                textcoords="offset points",
                color=color,
                weight="bold",
            )
        ax.set_xticks(sorted(set(d.yr.iloc[:-2:4]) | {d.yr.max()}))
        ax.set_ylim(28, 54)
        ax.legend(frameon=False, loc="upper left", ncol=2)
        ax.grid(axis="y", color="#dfebec")
        name = "benchmark"
    fig.text(0.065, 0.89, title, color=NAVY, size=20, weight="bold")
    fig.text(0.065, 0.82, subtitle, color="#436276", size=11)
    fig.text(0.065, 0.055, foot, color="#436276", size=9)
    ax.set_axisbelow(True)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=8, colors=NAVY)
    fig.savefig(REPORTS / f"{name}.png", dpi=155)
    plt.close(fig)


def main() -> None:
    REPORTS.mkdir(exist_ok=True)
    copyfile(RAW / "manifest.json", REPORTS / "manifest.json")
    with duckdb.connect(str(DB), read_only=True) as con:
        for name, query in QUERIES.items():
            df = con.sql(query).df()
            df.to_csv(REPORTS / f"{name}.csv", index=False, float_format="%.6f")
            if name in {"benchmark", "division_share"}:
                plot(df, name == "division_share")
            logging.info("%s: %d rows", name, len(df))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
