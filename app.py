"""Interactive local exploration of the warehouse."""

import duckdb
import streamlit as st
from src.ingest import DB

st.set_page_config(page_title="Sarawak water", layout="wide")
st.title("Sarawak water consumption")
if not DB.exists():
    st.info("Build the warehouse with the README quickstart to explore the data.")
    st.stop()

with duckdb.connect(str(DB), read_only=True) as db:
    bench = db.sql("SELECT * FROM benchmark ORDER BY yr").df()
    series = db.sql("SELECT * FROM water ORDER BY period").df()
    power = db.sql("SELECT * FROM utilities ORDER BY year").df()
    gaps = db.sql("SELECT * FROM monthly WHERE gap_m3!=0 ORDER BY period").df()

a, b, c = st.tabs(["State comparison", "Monthly records", "Electricity"])
with a:
    last = bench[bench.state == "Sarawak"].iloc[-1]
    st.subheader(f"Sarawak in {last.yr}")
    for col, label, v in zip(
        st.columns(3),
        ["Total", "Domestic", "Non-domestic"],
        [last.total_mld, last.domestic, last.nondomestic],
    ):
        col.metric(label, f"{v:,.0f} MLD")
    st.write("Non-domestic share (%)")
    st.line_chart(
        bench.pivot(index="yr", columns="state", values="nondomestic_pct"),
        color=["#ab5019", "#007d78"],
    )
    st.caption("MLD means million litres per day. National records are annual.")
with b:
    labels = {
        "ministry": "Ministry · five divisions",
        "sibu": "Sibu Water Board",
        "tariff": "Kuching Water Board",
    }
    filters = st.columns(4)
    source = filters[0].selectbox("Source", list(labels), format_func=labels.get)
    d = series[series.source == source]
    division = filters[1].selectbox("Division", sorted(d.division.unique()))
    d = d[d.division == division]
    yr = filters[2].selectbox("Year", sorted(d.period.dt.year.unique(), reverse=True))
    d = d[d.period.dt.year == yr]
    cat = filters[3].selectbox(
        "Category", ["total"] + sorted(set(d.category) - {"total"})
    )
    d = d[d.category == cat]
    st.caption(
        f"{len(d)} months listed • Cubic metres • Total uses the publisher’s figure. Missing values remain blank."
    )
    issues = gaps[
        (gaps.source == source) & (gaps.division == division) & (gaps.yr == yr)
    ]
    if len(issues):
        st.warning(
            f"Published totals differ from category sums in {len(issues)} months. See the gap table below."
        )
    st.bar_chart(d, x="period", y="m3", color="#007d78")
    st.dataframe(d[["period", "m3", "flag"]], hide_index=True)
    st.download_button(
        "Download selection", d.to_csv(index=False), "water_selection.csv"
    )
    if len(issues):
        st.dataframe(issues, hide_index=True)
with c:
    st.subheader("Electricity generation and consumption")
    st.caption(
        "GWh • 2025 covers January to June only. Water rates appear only for matching full years."
    )
    st.dataframe(power, hide_index=True)
