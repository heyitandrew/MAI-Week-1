"""Reusable reporting tables and metric definitions."""
import pandas as pd
import streamlit as st

from src.platform_metrics import FORMATS, metrics

HELP = {
    "ROI": "Return on investment · (revenue − ad spend) ÷ ad spend × 100. Excludes other costs.",
    "CPC": "Cost per click · ad spend ÷ clicks.",
    "CPA": "Cost per acquisition · ad spend ÷ purchases.",
    "CVR": "Conversion rate · purchases ÷ clicks × 100.",
    "CPM": "Cost per mille · ad spend ÷ impressions × 1,000.",
    "CTR": "Click-through rate · clicks ÷ impressions × 100.",
    "ROAS": "Return on ad spend · revenue ÷ ad spend.",
}
FIELDS = ["Spend", "Clicks", "Conversions", "ROI", "Revenue", "CPA", "CVR", "CPC",
          "ROAS", "Impressions", "CPM", "CTR"]


def report_table(df, keys):
    rows = []
    for labels, group in df.groupby(keys):
        row = dict(zip(keys, labels))
        row.update(metrics(group), Records=len(group))
        rows.append(row)
    result = pd.DataFrame(rows)
    return result[keys + FIELDS + ["Records"]]


def show_table(table, filename):
    styled = table.style.format(FORMATS, na_rep="N/A")
    def roi_style(value):
        if pd.isna(value):
            return ""
        return "background-color:#FDE8E6;color:#922A22" if value < 0 else "background-color:#DEF6EB;color:#166347"
    styled = styled.map(roi_style, subset=["ROI"])
    columns = {key: st.column_config.NumberColumn(help=text) for key, text in HELP.items()}
    st.dataframe(styled, hide_index=True, column_config=columns, width="stretch", height="auto")
    st.download_button("Download CSV", table.to_csv(index=False, float_format="%.2f"),
                       file_name=filename, mime="text/csv", key=filename,
                       icon=":material/download:", on_click="ignore")
