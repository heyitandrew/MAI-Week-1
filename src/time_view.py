import pandas as pd
import streamlit as st

from src.charts import COLORS, canvas
from src.platform_metrics import display
from src.reporting import FIELDS, HELP, report_table, show_table


@st.cache_data(show_spinner=False)
def time_table(df, interval, split):
    # Use one calendar for all platforms, even if some start later.
    days = df.date
    if interval == "Weekly":
        days = days.min() + pd.to_timedelta((days - days.min()).dt.days // 7 * 7, unit="D")
    elif interval == "Monthly":
        days = days.dt.to_period("M").dt.start_time.clip(lower=days.min())
    work = df.assign(Start=days, Platform=df.platform)
    keys = ["Start", "Platform"] if split else ["Start"]
    result = report_table(work, keys)
    end = result.Start
    if interval == "Weekly":
        end = end + pd.Timedelta(days=6)
    elif interval == "Monthly":
        end = end + pd.offsets.MonthEnd(0)
    result.insert(1, "End", end.clip(upper=df.date.max()))
    return result


def history(table, metric):
    fig = canvas(350)
    fig.update_layout(margin_l=76, margin_b=40, margin_r=36)
    split = "Platform" in table
    groups = table.groupby("Platform") if split else [("All selected", table)]
    for name, part in groups:
        labels = [f"{a:%b %d} – {b:%b %d, %Y}" if a != b else f"{a:%b %d, %Y}"
                  for a, b in zip(part.Start, part.End)]
        fig.add_scatter(x=part.Start.tolist(), y=part[metric].tolist(), name=name,
                        mode="lines+markers", marker_size=5, line_color=COLORS.get(name,"#255DF5"),
                        text=[display(metric,v) for v in part[metric]], customdata=labels,
                        hovertemplate="%{customdata}<br>%{text}")
    fig.update_layout(showlegend=split, legend=dict(orientation="h", y=1.17),
                      hovermode="x unified", margin_t=50 if split else 10)
    fig.update_yaxes(title=metric, automargin=True, rangemode="tozero", gridcolor="#E3EBF5",
                     tickprefix="$" if metric in ("Spend","Revenue","CPA","CPC","CPM") else "",
                     ticksuffix="%" if metric in ("ROI","CVR","CTR") else "×" if metric=="ROAS" else "")
    fig.update_xaxes(tickformat="%b %d", nticks=9)
    if table.Start.nunique() == 1:
        fig.update_xaxes(tickmode="array", tickvals=[table.Start.iloc[0]])
    return fig


def render_time(df):
    with st.container(border=True):
        a,b,c = st.columns(3)
        metric = a.selectbox("Measure", FIELDS, index=2, key="time_metric")
        interval = b.selectbox("Group dates", ["Daily","Weekly","Monthly"], index=1)
        split = c.selectbox("Show", ["By platform","Combined"]) == "By platform"
        table = time_table(df, interval, split)
        st.subheader(f"{interval} {metric}", help=HELP.get(metric))
        if table[metric].notna().any():
            st.plotly_chart(history(table, metric), key="history", theme=None, width="stretch")
        else:
            st.info("This metric is undefined for the selected records. Try another measure.")
        st.caption({"Daily":"Each point represents one day.",
                    "Weekly":"Seven-day periods begin on the first selected day. The last period may be shorter.",
                    "Monthly":"Calendar months include only selected dates."}[interval])
    st.markdown("**Period breakdown**")
    show_table(table.assign(Start=table.Start.dt.date, End=table.End.dt.date), "time-series.csv")
