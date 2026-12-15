from pathlib import Path

import streamlit as st

from src.campaign_view import render_campaigns
from src.time_view import render_time
from src.reporting import HELP
from src.data_loader import load_data
from src.period_filters import filter_data
from src.overview import render_overview
from src.platform_view import render_platforms

st.set_page_config(page_title="Marketing Performance", layout="wide")
st.title("Marketing Performance")
st.html("""
<style>
@media (max-width: 760px) { .stMainBlockContainer {padding-inline:1rem} .stMainBlockContainer h1 {font-size:1.6rem} }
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

with platforms:
    render_platforms(df)

with campaigns:
    render_campaigns(df)

with trends:
    render_time(df)

with st.sidebar.expander("Metric definitions"):
    for abbreviation, definition in HELP.items():
        st.markdown(f"**{abbreviation}**  {definition}")
    st.caption("A conversion is a purchase. Undefined ratios appear as N/A.")
