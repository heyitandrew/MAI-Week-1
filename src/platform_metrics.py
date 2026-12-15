"""Use the same calculations for individual platforms and the portfolio."""
import pandas as pd

from src.metrics import calculate_metrics, ratio

COLUMNS = {"platform": "Platform", "spend": "Spend", "clicks": "Clicks",
           "conversions": "Conversions", "revenue": "Revenue", "roi_pct": "ROI",
           "cpc": "CPC", "cpa": "CPA", "conversion_rate_pct": "CVR"}
FORMATS = {"Spend": "${:,.2f}", "Clicks": "{:,}", "Conversions": "{:,}",
           "Revenue": "${:,.2f}", "ROI": "{:,.2f}%", "CPC": "${:,.2f}",
           "CPA": "${:,.2f}", "CVR": "{:.2f}%", "CPM": "${:,.2f}",
           "CTR": "{:.2f}%", "ROAS": "{:.2f}×", "Impressions": "{:,}"}


def display(metric, value):
    return "N/A" if pd.isna(value) else FORMATS[metric].format(value)


def metrics(rows):
    base = calculate_metrics(rows)
    result = {label: base[key] for key, label in COLUMNS.items() if key != "platform"}
    impressions = int(rows.impressions.sum())
    result.update(Impressions=impressions, CPM=ratio(base["spend"], impressions, 1000),
                  CTR=ratio(base["clicks"], impressions, 100),
                  ROAS=ratio(base["revenue"], base["spend"]))
    return result


def summarize(df):
    rows = {name: metrics(group) for name, group in df.groupby("platform")}
    platforms = pd.DataFrame.from_dict(rows, orient="index", dtype=float)
    platforms.index.name = "Platform"
    for key in ("Impressions", "Conversions", "Clicks"):
        platforms[key] = platforms[key].astype(int)
    return platforms.sort_values("Spend", ascending=False), metrics(df)


def shares(platforms, total):
    return pd.DataFrame({key: platforms[key] * 100 / total[key] if total[key] else float("nan")
                         for key in ("Spend", "Conversions", "Revenue")}, index=platforms.index)


def insight(parts):
    if len(parts) == 1:
        return "One platform selected. Add another platform to compare performance."
    gaps = parts.Conversions - parts.Spend
    if gaps.isna().all():
        return "A share comparison requires both spend and conversions."
    name = gaps.idxmax()
    return (f"{name} drove {parts.loc[name, 'Conversions']:.1f}% of conversions "
            f"on {parts.loc[name, 'Spend']:.1f}% of spend.")


def scorecard(platforms, total):
    table = platforms[list(COLUMNS.values())[1:]].reset_index()
    table.loc[len(table)] = {"Platform": "Total", **total}
    return table
