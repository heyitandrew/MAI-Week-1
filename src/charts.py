import pandas as pd
import plotly.graph_objects as go

from src.analytics import trend_data

COLORS = {"Google Ads": "#3478F6", "Facebook": "#5055D9",
          "Instagram": "#DE3589", "TikTok": "#10AEA6"}


def canvas(height):
    fig = go.Figure()
    fig.update_layout(height=height, margin=dict(l=6, r=18, t=19, b=5),
                      font=dict(family="Inter, Arial, sans-serif", color="#33435A"),
                      plot_bgcolor="white", paper_bgcolor="white", template="none",
                      hoverlabel=dict(bgcolor="white"), showlegend=False)
    return fig


def trend_chart(df, previous, interval, metric):
    fig = canvas(236)
    fig.update_layout(margin_l=58, margin_b=36, margin_r=30)
    currency = metric in ("spend", "revenue")
    prefix = "$" if currency else ""
    suffix = "%" if metric == "roi_pct" else ""
    fmt = ",.2f" if currency or suffix else ",.0f"
    for label, data, color in [("Current", df, "#255DF5"), ("Previous", previous, "#828FA6")]:
        if data is None:
            continue
        current = label == "Current"
        rows = trend_data(data, interval, metric, df.date.min() - data.date.min())
        x, y, dates = zip(*rows)
        fig.add_scatter(x=x, y=y, customdata=dates, name=label, mode="lines+markers",
                        line=dict(color=color, width=2.5, dash="solid" if current else "dash"),
                        marker=dict(size=6, color="white", line=dict(color=color, width=1.8)),
                        fill="tozeroy" if current else None, fillcolor="rgba(37,93,245,.08)",
                        hovertemplate="%{customdata}<br>"+prefix+"%{y:"+fmt+"}"+suffix)
    fig.update_yaxes(gridcolor="#E7ECF4", tickprefix=prefix, ticksuffix=suffix, rangemode="tozero")
    fig.update_xaxes(showgrid=False, nticks=9, tickformat="%b" if interval=="Monthly" else "%b %d")
    if len(x) == 1:
        fig.update_xaxes(tickvals=[x[0]], tickmode="array")
    fig.update_layout(showlegend=previous is not None, legend=dict(orientation="h", y=1.18))
    return fig


def platform_chart(summary, metric, benchmark=None):
    fig = canvas(165)
    labels = []
    for v in summary[metric]:
        if pd.isna(v):
            labels.append("N/A")
        else:
            labels.append(f"${v:,.0f}" if metric == "spend" else f"{v:.2f}%")
    values = summary[metric].fillna(0)
    fig.add_bar(x=values.tolist(), y=summary.platform.tolist(), orientation="h",
                marker_color=[COLORS.get(p, "#64748B") for p in summary.platform],
                text=labels, textposition="outside", cliponaxis=False, width=.56,
                hovertemplate="%{y} · %{text}<extra></extra>")
    low, high = min(0, values.min()), max(0, values.max())
    pad = max(high - low, 1) * .38
    fig.update_xaxes(range=[low - (pad if low < 0 else 0), high + pad],
                     showticklabels=False, showgrid=False, zerolinecolor="#CBD5E1")
    fig.update_yaxes(autorange="reversed", automargin=True, ticksuffix="  ")
    if benchmark is not None:
        fig.add_vline(x=benchmark, line_dash="dash", line_color="#63728D", line_width=1.5,
                      annotation_text=f"{benchmark:.2f}%", annotation_position="top")
    return fig
