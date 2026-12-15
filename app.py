"""Read-only Streamlit explorer for the published Sarawak utility reports."""

from pathlib import Path
import altair as alt
import pandas as pd
import streamlit as st

REPORTS = Path(__file__).resolve().parent / "reports"
REPO = "https://github.com/Aqillz/sarawak-utility-consumption"
TEAL = "#006C70"
COPPER = "#AD531C"
st.set_page_config(page_title="Sarawak water consumption", layout="centered")


def read(name: str, dates: bool = False) -> pd.DataFrame:
    return pd.read_csv(
        REPORTS / f"{name}.csv", parse_dates=["period"] if dates else None
    )


def download(frame: pd.DataFrame, filename: str, label: str = "Download CSV") -> None:
    st.download_button(
        label,
        frame.to_csv(index=False),
        filename,
        "text/csv",
        icon=":material/download:",
        on_click="ignore",
    )


def show(chart: alt.Chart) -> None:
    st.altair_chart(
        chart.properties(height=275)
        .configure_view(stroke=None)
        .configure_axis(
            labelColor="#405869",
            labelFontSize=12,
            titleColor="#405869",
            gridColor="#E0E8EA",
            domain=False,
            ticks=False,
            labelPadding=9,
        ),
        theme=None,
        width="stretch",
    )


def overview():
    data = read("benchmark")
    sw = data[data.state == "Sarawak"].sort_values("yr")
    latest = sw.iloc[-1]
    prev = sw.iloc[-2]
    country = data[data.state == "Malaysia"].iloc[-1]
    st.caption(f"{latest.yr}   /   Annual average in million litres per day (MLD)")
    for col, label, field in zip(
        st.columns(3),
        ["Total demand", "Domestic", "Non-domestic"],
        ["total_mld", "domestic", "nondomestic"],
    ):
        col.metric(
            label,
            f"{latest[field]:,.0f}",
            delta=f"{latest[field] - prev[field]:+,.0f} MLD vs {prev.yr}",
            delta_color="off",
        )
    st.subheader("Non-domestic share of water use", anchor=False)
    gap = latest.nondomestic_pct - country.nondomestic_pct
    st.write(
        f"In {latest.yr}, non-domestic accounts used **{latest.nondomestic_pct:.1f}%** of Sarawak’s water, {abs(gap):.1f} percentage points {'above' if gap > 0 else 'below'} the national share."
    )
    data["share"] = data.nondomestic_pct / 100
    chart = (
        alt.Chart(data)
        .mark_line(strokeWidth=2.8, point=alt.OverlayMarkDef(size=28, filled=True))
        .encode(
            x=alt.X(
                "yr:Q",
                title=None,
                axis=alt.Axis(format="d", tickMinStep=1, tickCount=6, grid=False),
            ),
            y=alt.Y(
                "share:Q",
                title=None,
                scale=alt.Scale(zero=False),
                axis=alt.Axis(format=".0%"),
            ),
            color=alt.Color(
                "state:N",
                title=None,
                scale=alt.Scale(domain=["Sarawak", "Malaysia"], range=[TEAL, COPPER]),
                legend=alt.Legend(orient="top", labelFontSize=13),
            ),
            tooltip=[
                alt.Tooltip("state:N", title="Area"),
                alt.Tooltip("yr:Q", title="Year", format="d"),
                alt.Tooltip("share:Q", title="Non-domestic", format=".1%"),
                alt.Tooltip("total_mld:Q", title="Total MLD", format=",.0f"),
            ],
        )
    )
    show(chart)
    st.caption(
        "Source · [Water consumption by state and sector](https://data.gov.my/data-catalogue/water_consumption) · Annual observations, 2003–2024"
    )
    with st.expander("Annual figures and download"):
        d = data.drop(columns="share").sort_values(["yr", "state"], ascending=False)
        st.dataframe(d, hide_index=True)
        download(d, "benchmark.csv")


def divisions():
    d = read("division_share")
    st.subheader("Share of five divisions’ water use", anchor=False)
    year, basis = st.columns([1, 2])
    yr = year.selectbox(
        "Coverage",
        [2017, 2018],
        format_func=lambda n: "2017 · Full year" if n == 2017 else "2018 · Jan–Sep",
    )
    measure = basis.radio(
        "Calculation", ["Category sums", "Published totals"], horizontal=True
    )
    share = "share_pct" if measure == "Category sums" else "published_share_pct"
    d = d[d.yr == yr].sort_values(share, ascending=False)
    if yr == 2017:
        st.write(
            "In Bintulu, Miri and Limbang, the reported totals omit an amount equal to domestic consumption. Switch calculations to see how the ranking changes."
        )
    else:
        st.write(
            "All five divisions report January through September only. Their totals agree with the category sums."
        )
    show(
        alt.Chart(d)
        .mark_bar(color=TEAL, size=25)
        .encode(
            y=alt.Y("division:N", sort="-x", title=None),
            x=alt.X(f"{share}:Q", title="Share of observed demand (%)"),
            tooltip=[
                alt.Tooltip("division:N", title="Division"),
                alt.Tooltip(f"{share}:Q", title="Share (%)", format=".1f"),
            ],
        )
    )
    st.dataframe(
        d[["division", "components_m3", "published_m3", share]]
        .rename(
            columns={
                "division": "Division",
                "components_m3": "Category sum (m³)",
                "published_m3": "Published (m³)",
                share: "Share (%)",
            }
        )
        .round(1),
        hide_index=True,
    )
    download(d, f"divisions-{yr}.csv")


def monthly():
    series = read("monthly_categories", True)
    gaps = read("gaps", True)
    labels = {
        "ministry": "Ministry · five divisions",
        "sibu": "Sibu Water Board",
        "tariff": "Kuching Water Board",
    }
    left, right = st.columns(2)
    source = left.selectbox("Source", list(labels), format_func=labels.get)
    d = series[series.source == source]
    division = right.selectbox("Division", sorted(d.division.unique()))
    d = d[d.division == division]
    yr = left.selectbox("Year", sorted(d.period.dt.year.unique(), reverse=True))
    d = d[d.period.dt.year == yr]
    cat = right.selectbox(
        "Category",
        ["total"] + sorted(set(d.category) - {"total"}),
        format_func=lambda k: {
            "tg_manis_jbalb": "Tg. Manis (JBALB)",
            "domestic_commercial": "Domestic / commercial",
        }.get(k, k.replace("_", " ").capitalize()),
    )
    d = d[d.category == cat]
    st.subheader(f"{division} in {yr}", anchor=False)
    st.caption(
        f"{d.m3.count()} of 12 months with values · Cubic metres (m³) · Total uses the publisher’s figure."
    )
    issues = gaps[
        (gaps.source == source) & (gaps.division == division) & (gaps.yr == yr)
    ]
    if len(issues):
        st.warning(
            f"Published totals differ from category sums in {len(issues)} months. See the gap table below."
        )
    d = d.copy()
    d["month"] = d.period.dt.strftime("%b")
    show(
        alt.Chart(d)
        .mark_bar(color=TEAL)
        .encode(
            x=alt.X(
                "month:N",
                sort=d.month.tolist(),
                axis=alt.Axis(labelAngle=0),
                title=None,
            ),
            y=alt.Y("m3:Q", title="m³", axis=alt.Axis(format="~s")),
            tooltip=["month", alt.Tooltip("m3:Q", title="m³", format=",.0f")],
        )
    )
    st.dataframe(d[["month", "m3", "flag"]], hide_index=True)
    download(d.drop(columns="month"), "water_selection.csv", "Download selection")
    if len(issues):
        st.dataframe(
            issues[["period", "published_m3", "components_m3", "gap_m3"]],
            hide_index=True,
        )


def electricity():
    data = read("utilities")
    st.subheader("Electricity generation and consumption", anchor=False)
    st.write(
        "The chart compares complete years. The table includes January through June 2025 separately."
    )
    full = data[data.months == 12].rename(
        columns={"generated_gwh": "Generated", "consumed_gwh": "Consumed"}
    )
    bars = full.melt(
        id_vars="year",
        value_vars=["Generated", "Consumed"],
        var_name="Measure",
        value_name="GWh",
    )
    show(
        alt.Chart(bars)
        .mark_bar()
        .encode(
            x=alt.X("year:O", title=None, axis=alt.Axis(labelAngle=0)),
            xOffset="Measure:N",
            y="GWh:Q",
            color=alt.Color(
                "Measure:N",
                scale=alt.Scale(domain=["Generated", "Consumed"], range=[TEAL, COPPER]),
                legend=alt.Legend(orient="top", title=None),
            ),
            tooltip=["year:O", "Measure:N", "GWh:Q"],
        )
    )
    st.dataframe(data, hide_index=True)
    download(data, "utilities.csv")


st.title("Sarawak water consumption", anchor=False)
panels = st.tabs(["State comparison", "Divisions", "Monthly records", "Electricity"])
for panel, render in zip(panels, [overview, divisions, monthly, electricity]):
    with panel:
        render()
st.divider()
st.caption(
    f"[Sources and methods]({REPO}#sources-and-scope)   ·   [Quality checks]({REPO}/blob/main/docs/quality.md)   ·   [GitHub]({REPO})"
)
