from pathlib import Path

import streamlit as st

from src.data_loader import load_data
from src.filters import filter_data
from src.metrics import calculate_metrics

st.set_page_config(page_title="Campaign Dashboard", layout="wide")
st.title("Campaign Dashboard")
st.caption("MAI Week 1 · Simulated campaign performance · USD")

source = Path(__file__).parent / "data" / "mock_campaigns.csv"
try:
    df = load_data(source.read_bytes())
except OSError:
    st.error("Could not read data/mock_campaigns.csv. Check that the file exists and is readable.")
    st.stop()
except ValueError as error:
    st.error(str(error))
    st.stop()

df = filter_data(df)
if df.empty:
    st.info("No matching records. Widen the date range or reset filters in the sidebar.")
    st.stop()

metrics = calculate_metrics(df)
roi = metrics["roi_pct"]
cards = st.columns(4)
cards[0].metric("Spend", f"${metrics['spend']:,.2f}", border=True)
cards[1].metric("Clicks", f"{metrics['clicks']:,}", border=True)
cards[2].metric("Conversions", f"{metrics['conversions']:,}", border=True)
cards[3].metric("ROI", "N/A" if roi is None else f"{roi:.2f}%", border=True,
                help="Revenue minus spend, divided by spend. Excludes other costs.")

overview, platforms, campaigns, trends = st.tabs(
    ["Overview", "Platform Comparison", "Campaign Details", "Time Series"]
)
record_count = "1 record" if len(df) == 1 else f"{len(df):,} records"
with overview:
    campaign_count = len(df[["platform", "campaign"]].drop_duplicates())
    plural_platform = "" if df.platform.nunique() == 1 else "s"
    plural_campaign = "" if campaign_count == 1 else "s"
    st.subheader("Dataset summary")
    st.write(f"{df.date.min():%b %d, %Y} – {df.date.max():%b %d, %Y} · "
             f"{record_count} · {df.platform.nunique()} platform{plural_platform} · "
             f"{campaign_count} campaign{plural_campaign}")
    st.caption("All records passed validation.")
    st.subheader("Data preview")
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
