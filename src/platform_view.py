from html import escape

import pandas as pd
import streamlit as st

from src.platform_charts import color, contribution, efficiency, scatter
from src.reporting import HELP
from src.platform_metrics import FORMATS, display, insight, scorecard, shares, summarize

NAMES = {"CPA": "Cost per acquisition", "CPC": "Cost per click", "CPM": "Cost per 1,000 impressions",
         "CVR": "Conversion rate", "CTR": "Click-through rate", "ROI": "Return on investment",
         "ROAS": "Return on ad spend"}


def leaders(platforms):
    specs = [("Highest ROI", "ROI", "target"), ("Lowest CPA", "CPA", "payments"),
             ("Most conversions", "Conversions", "group"), ("Most clicks", "Clicks", "ads_click")]
    for col, (heading, key, icon) in zip(st.columns(4), specs):
        values = platforms[key].dropna()
        best = values.min() if key == "CPA" else values.max()
        winners = values[values == best].index.tolist()
        label = " / ".join(winners) or "No data"
        shade = color(label)
        with col.container(border=True):
            st.markdown(f":blue[:material/{icon}:] {heading}")
            st.html(f'<div style="border-left:3px solid {shade};padding-left:10px">'
                    f'<b>{escape(label)}</b><div style="font-size:1.55rem;font-weight:700">'
                    f'{display(key, best)}</div></div>')


def chart(fig):
    st.plotly_chart(fig, theme=None, width="stretch", config={"displayModeBar": False})


def style_column(series):
    # The last row is the portfolio, which should never compete for the lead.
    data = series.iloc[:-1]
    styles = [""] * len(data)
    if series.name in ("CPA", "CPC", "ROI", "CVR") and data.nunique() > 1:
        best, worst = data.max(), data.min()
        if series.name in ("CPA", "CPC"):
            best, worst = worst, best
        styles = ["background-color:#DBF8E7;color:#135D39" if v == best else
                  "background-color:#FFF0EF;color:#96332B" if v == worst else "" for v in data]
    return styles + ["background-color:#E5EFFF;color:#102B61"]


def render_table(table):
    heading, export = st.columns([3, 1])
    heading.markdown("**Platform scorecard**")
    export.download_button("Download CSV", table.to_csv(index=False, float_format="%.2f"),
                           file_name="platform-comparison.csv", mime="text/csv",
                           icon=":material/download:", on_click="ignore")
    styled = table.style.format({k: FORMATS[k] for k in table if k in FORMATS}, na_rep="N/A")
    config = {key: st.column_config.NumberColumn(help=HELP[key]) for key in table if key in NAMES}
    st.dataframe(styled.apply(style_column), hide_index=True, width="stretch", column_config=config)
    st.caption("Green marks the strongest efficiency value and red the weakest. Blue shows the filtered total.")


def render_platforms(df):
    platforms, total = summarize(df)
    parts = shares(platforms, total)
    leaders(platforms)
    st.info(insight(parts), icon=":material/lightbulb:")
    left, right = st.columns([1.12, 1])
    with left.container(border=True):
        st.markdown("**Investment vs. return**")
        a, b = st.columns(2)
        x = a.selectbox("Horizontal axis", ["Spend", "Clicks", "Impressions"], label_visibility="collapsed")
        y = b.selectbox("Vertical axis", ["ROI", "CVR", "CPA"], label_visibility="collapsed")
        fig = scatter(platforms, total, x, y)
        if fig is None:
            st.info("No defined values. Choose another metric.")
        else:
            chart(fig)
            st.caption("Bubble size shows conversions. Dashed lines mark mean " + x.lower() +
                       " and overall " + y + "." if len(platforms)>1 else "Bubble size shows conversions.")
            if platforms[y].isna().any():
                st.caption("Platforms without a defined " + y + " are omitted.")
    with right.container(border=True):
        st.markdown("**Budget vs. contribution**")
        st.caption("Each bar shows a share of the filtered total.")
        if parts.isna().all().all():
            st.info("No spend, conversions or revenue in this selection.")
        else:
            chart(contribution(parts))
            st.caption("Shares are omitted when the corresponding total is zero.")
    for col, options, direction in zip(st.columns(2), [["CPA","CPC","CPM"], ["CVR","CTR","ROI","ROAS"]],
                                       ["Lower", "Higher"]):
        with col.container(border=True):
            metric = st.selectbox(direction + " is better", options, format_func=NAMES.get,
                                  label_visibility="collapsed")
            st.caption(f"{direction} is better · Overall {metric}  {display(metric, total[metric])}")
            chart(efficiency(platforms, total, metric))
    with st.container(border=True):
        render_table(scorecard(platforms, total))
