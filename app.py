from pathlib import Path

import streamlit as st

from src.data_loader import load_data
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

metrics = calculate_metrics(df)
roi = metrics["roi_pct"]
cards = st.columns(4)
cards[0].metric("Spend", f"${metrics['spend']:,.2f}", border=True)
cards[1].metric("Clicks", f"{metrics['clicks']:,}", border=True)
cards[2].metric("Conversions", f"{metrics['conversions']:,}", border=True)
cards[3].metric("ROI", "N/A" if roi is None else f"{roi:.2f}%", border=True,
                help="Revenue minus spend, divided by spend. Excludes other costs.")

st.subheader("Dataset summary")
st.write(f"{df.date.min():%b %d, %Y} – {df.date.max():%b %d, %Y} · "
         f"{len(df):,} records · {df.platform.nunique()} platforms · "
         f"{df[['platform', 'campaign']].drop_duplicates().shape[0]} campaigns")
st.caption("All records passed validation.")
st.subheader("Data preview")
st.caption("First 10 records in CSV order")
preview = df.head(10).copy()
preview["date"] = preview.date.dt.strftime("%Y-%m-%d")
for field in ["spend", "revenue"]:
    preview[field] = preview[field].map("${:,.2f}".format)
preview["roi_pct"] = preview.roi_pct.map("{:.2f}%".format, na_action="ignore").fillna("N/A")
st.dataframe(preview, hide_index=True, width="stretch")
