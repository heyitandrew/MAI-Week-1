from html import escape

import pandas as pd
import streamlit as st

from src.analytics import change, grouped, insight
from src.charts import platform_chart, trend_chart
from src.metrics import calculate_metrics
from src.reporting import HELP

METRICS = {"Conversions": "conversions", "Clicks": "clicks", "Spend": "spend",
           "ROI": "roi_pct", "Revenue": "revenue"}


def cards(totals, previous):
    prior = calculate_metrics(previous) if previous is not None else {}
    specs = [("Total spend", "spend", "${:,.2f}", "payments"),
             ("Clicks", "clicks", "{:,}", "ads_click"),
             ("Conversions", "conversions", "{:,}", "target"),
             ("ROI", "roi_pct", "{:.2f}%", "monitoring")]
    for col, (label, key, fmt, icon) in zip(st.columns(4), specs):
        value = totals[key]
        delta = change(key, value, prior.get(key))
        col.metric(label, fmt.format(value) if value is not None else "N/A",
                   delta=delta, delta_color="off" if key == "spend" else "normal",
                   border=True, help=HELP.get(label), icon=f":material/{icon}:")
    if prior:
        st.caption(f"Compared with {previous.date.min():%b %d} – {previous.date.max():%b %d, %Y} · "
                   "ROI changes in percentage points · Undefined changes omitted")


def ranking(df):
    heading, direction, order = st.columns([2, 1, 1])
    heading.markdown("**Campaign rankings**")
    bottom = direction.selectbox("Show", ["Top 5", "Bottom 5"], label_visibility="collapsed")
    metric = order.selectbox("Rank by", ["ROI", "Conversions", "Spend"], label_visibility="collapsed")
    key = METRICS[metric]
    ranked = grouped(df, ["platform", "campaign"]).dropna(subset=[key])
    ranked = ranked.sort_values(key, ascending=bottom == "Bottom 5").head(5)
    if ranked.empty:
        st.info("No campaigns have a defined ROI for this selection.")
        return
    rows = []
    for item in ranked.itertuples():
        name = item.platform + " · " + item.campaign.removeprefix(item.platform + " - ")
        color = "#15803D" if item.roi_pct and item.roi_pct > 0 else "#334155"
        roi = "N/A" if pd.isna(item.roi_pct) else f"{item.roi_pct:.2f}%"
        rows.append(f'<tr><td>{escape(name)}</td><td>${item.spend:,.0f}</td>'
                    f'<td>{item.conversions:,}</td><td style="color:{color}"><b>{roi}</b></td></tr>')
    st.html('<div style="overflow:auto"><table class="summary"><tr><th>Campaign</th>'
            '<th>Spend</th><th>Conversions</th><th>ROI</th></tr>' + "".join(rows) + '</table></div>')


def efficiency(totals):
    st.markdown("**Efficiency**")
    rows = []
    for label, key in [("Revenue", "revenue"), ("Cost per click", "cpc"),
                       ("Cost per acquisition", "cpa"), ("Conversion rate", "conversion_rate_pct")]:
        value = totals[key]
        fmt = "{:.2f}%" if key == "conversion_rate_pct" else "${:,.2f}"
        text = "N/A" if value is None else fmt.format(value)
        rows.append(f"<tr><td>{label}</td><td><b>{text}</b></td></tr>")
    st.html('<table class="summary efficiency">' + "".join(rows) + '</table>')


def plot(fig):
    st.plotly_chart(fig, theme=None, width="stretch", config={"displayModeBar": False})


def render_overview(df, previous):
    totals = calculate_metrics(df)
    summary = grouped(df, "platform").sort_values("spend", ascending=False)
    cards(totals, previous)
    st.info(insight(summary, totals), icon=":material/lightbulb:")
    with st.container(border=True):
        title, measure, period = st.columns([4, 1.3, 1.1])
        title.markdown("**Performance over time**")
        metric = measure.selectbox("Trend metric", list(METRICS), label_visibility="collapsed")
        interval = period.selectbox("Interval", ["Weekly", "Daily", "Monthly"], label_visibility="collapsed")
        plot(trend_chart(df, previous, interval, METRICS[metric]))
    left, right = st.columns(2)
    with left.container(border=True):
        st.markdown("**Spend by platform**")
        plot(platform_chart(summary, "spend"))
    with right.container(border=True):
        st.markdown("**ROI by platform**")
        plot(platform_chart(summary, "roi_pct", totals["roi_pct"]))
    main, side = st.columns([2.2, 1])
    with main.container(border=True):
        ranking(df)
    with side.container(border=True):
        efficiency(totals)
