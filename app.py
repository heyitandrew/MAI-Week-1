from pathlib import Path

import streamlit as st

from src.data_loader import load_data
from src.period_filters import filter_data
from src.overview import render_overview

st.set_page_config(page_title="Campaign Dashboard", layout="wide")
st.title("Marketing Performance")
st.html("""
<style>
.stMainBlockContainer {padding-top:3.6rem;padding-bottom:2rem}
.stMainBlockContainer h1 {font-size:2rem;letter-spacing:-.03em;padding-bottom:.2rem}
.stMainBlockContainer [data-testid="stVerticalBlock"] {gap:.75rem}
[data-testid="stMetric"], [data-testid="stVerticalBlockBorderWrapper"] > div {background:white}
[data-testid="stVerticalBlock"][style*="border:"] {background:white}
[data-testid="stMetricValue"] {font-size:clamp(1.32rem,2.1vw,2rem);font-weight:700}
table.summary {width:100%;font-size:.86rem;border-collapse:collapse}
.summary :is(th,td) {text-align:right;border:0;border-bottom:1px solid #e6ebf2;padding:9px 4px;white-space:nowrap}
.summary th {color:#52637b;font-weight:500}
.summary :is(th,td):first-child {text-align:left}
.summary.efficiency td {padding:16px 2px}
</style>
""")

source = Path(__file__).parent / "data" / "mock_campaigns.csv"
try:
    df = load_data(source.read_bytes())
except OSError:
    st.error("Could not read data/mock_campaigns.csv. Check that the file exists and is readable.")
    st.stop()
except ValueError as error:
    st.error(str(error))
    st.stop()

df, previous = filter_data(df)
if df.empty:
    st.info("No matching records. Widen the date range or reset filters in the sidebar.")
    st.stop()

record_count = "1 record" if len(df) == 1 else f"{len(df):,} records"
n_platforms = df.platform.nunique()
n_campaigns = len(df[["platform", "campaign"]].drop_duplicates())
st.write(f"{df.date.min():%b %d, %Y} – {df.date.max():%b %d, %Y} · "
         f"{record_count} · {n_platforms} platform{'s' if n_platforms != 1 else ''} · "
         f"{n_campaigns} campaign{'s' if n_campaigns != 1 else ''}")
overview, platforms, campaigns, trends = st.tabs(
    ["Overview", "Platform Comparison", "Campaign Details", "Time Series"]
)
with overview:
    render_overview(df, previous)
with overview.expander("Source data preview"):
    st.caption("Up to 10 matching records in CSV order")
    preview = df.head(10).copy()
    preview["date"] = preview.date.dt.strftime("%Y-%m-%d")
    for field in ["spend", "revenue"]:
        preview[field] = preview[field].map("${:,.2f}".format)
    preview["roi_pct"] = preview.roi_pct.map("{:.2f}%".format, na_action="ignore").fillna("N/A")
    st.dataframe(preview, hide_index=True, width="stretch")

# These counts let us verify that each view receives the same filtered rows.
with platforms:
    st.caption(record_count + " · Grouped by platform")
    st.dataframe(df.groupby("platform").size().reset_index(name="Records"), hide_index=True)

with campaigns:
    st.caption(record_count + " · Grouped by campaign")
    counts = df.groupby(["platform", "campaign"]).size().reset_index(name="Records")
    st.dataframe(counts, hide_index=True)

with trends:
    st.caption(record_count + " · Grouped by day")
    daily = df.groupby(df.date.dt.date).size().reset_index(name="Records")
    st.dataframe(daily, hide_index=True)
