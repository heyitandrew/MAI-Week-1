"""Plotly figures for the platform comparison tab."""
import math

import pandas as pd

from src.charts import COLORS, canvas
from src.platform_metrics import display


def color(name):
    return COLORS.get(name, "#64748B")


def scatter(platforms, total, x, y):
    fig = canvas(300)
    points = platforms.dropna(subset=[x, y])
    if points.empty:
        return None
    maximum = max(1, platforms.Conversions.max())
    for name, row in points.iterrows():
        # Scale bubble area with purchases. Keep zero-purchase markers visible.
        size = max(9, 42 * math.sqrt(row.Conversions / maximum))
        details = "<br>".join(f"{k}  {display(k, row[k])}" for k in row.index)
        pos = "bottom center" if row[y] == points[y].max() else "top center"
        fig.add_scatter(x=[row[x]], y=[row[y]], name=name, text=[name],
                        mode="markers+text", textposition=pos, cliponaxis=False,
                        marker=dict(size=size, color=color(name), opacity=.83),
                        hovertemplate="<b>%{text}</b><br>" + details + "<extra></extra>")
    fig.update_layout(margin=dict(t=36, l=50, r=44, b=44))
    for axis, metric in [(fig.update_xaxes, x), (fig.update_yaxes, y)]:
        low, high = points[metric].min(), points[metric].max()
        pad = max(high-low, abs(high)*.35, 1)*.32
        axis(title_text=metric, title_font_size=12, gridcolor="#E5ECF6",
             range=[low-pad, high+pad], nticks=5, zeroline=False,
             tickprefix="$" if metric in ["Spend", "CPA"] else "",
             ticksuffix="%" if metric in ["ROI", "CVR"] else "")
    if len(platforms) > 1:
        line = dict(line_dash="dash", line_width=1, line_color="#75839A", layer="below")
        fig.add_vline(x=platforms[x].mean(), **line)
        if total[y] is not None:
            fig.add_hline(y=total[y], **line)
    return fig


def contribution(parts):
    fig = canvas(300)
    for key, shade in zip(parts.columns, ["#ABBBD0", "#2563EB", "#0DA99D"]):
        if parts[key].isna().all():
            continue
        fig.add_bar(y=parts.index.tolist(), x=parts[key].tolist(), orientation="h",
                    marker_color=shade, name=key, texttemplate="%{x:.0f}%",
                    textposition="outside", cliponaxis=False,
                    hovertemplate="%{y} · "+key+" %{x:.1f}%<extra></extra>")
    fig.update_layout(barmode="group", showlegend=True, legend=dict(
        orientation="h", y=1.02, yanchor="bottom", font_size=11), margin_t=38, margin_r=34, margin_b=32)
    fig.update_xaxes(ticksuffix="%", rangemode="tozero", gridcolor="#E5ECF6", nticks=5)
    fig.update_yaxes(autorange="reversed", ticksuffix="  ", automargin=True)
    return fig


def efficiency(platforms, total, metric):
    fig = canvas(185)
    values = platforms[metric]
    labels = [display(metric, v) for v in values]
    fig.add_bar(y=platforms.index.tolist(), x=values.fillna(0).tolist(), orientation="h",
                marker_color=[color(n) for n in platforms.index], width=.55,
                text=labels, textposition="outside", cliponaxis=False,
                hovertemplate="%{y} · %{text}<extra></extra>")
    if total[metric] is not None:
        fig.add_vline(x=total[metric], line_dash="dash", line_width=1.3,
                      line_color="#667790", layer="below")
    fig.update_layout(margin_r=68, margin_b=30)
    fig.update_xaxes(rangemode="tozero", showgrid=True, gridcolor="#E5ECF6", nticks=5,
                     tickprefix="$" if metric in ("CPA", "CPM", "CPC") else "",
                     ticksuffix="×" if metric == "ROAS" else "%" if metric in ("CVR","CTR","ROI") else "")
    fig.update_yaxes(autorange="reversed", ticksuffix="  ", automargin=True)
    return fig
