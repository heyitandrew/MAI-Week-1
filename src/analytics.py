"""Overview calculations shared by tables and charts."""
import pandas as pd

from src.metrics import calculate_metrics


def grouped(df, keys):
    rows = []
    for name, group in df.groupby(keys):
        names = name if isinstance(name, tuple) else (name,)
        labels = [keys] if isinstance(keys, str) else keys
        rows.append({**dict(zip(labels, names)), **calculate_metrics(group)})
    return pd.DataFrame(rows)


def change(key, current, previous):
    if current is None or previous is None:
        return None
    if key == "roi_pct":
        return f"{current - previous:+.2f} pp"
    if previous:
        return f"{(current / previous - 1):+.1%}"
    return None


def insight(platforms, totals):
    if not totals["conversions"]:
        return "No conversions were recorded for this selection."
    best = platforms.sort_values("conversions", ascending=False).iloc[0]
    if len(platforms) > 1 and totals["spend"]:
        return (f"{best.platform} drove {best.conversions / totals['conversions']:.0%} of conversions "
                f"on {best.spend / totals['spend']:.0%} of spend.")
    return f"Conversion rate was {totals['conversion_rate_pct']:.2f}% across {totals['clicks']:,} clicks."


def trend_data(df, interval, metric, offset=pd.Timedelta(0)):
    # Align previous dates to this period before grouping into identical windows.
    aligned = df.date + offset
    if interval == "Monthly":
        buckets = aligned.dt.to_period("M").dt.start_time
    elif interval == "Weekly":
        buckets = aligned.min() + pd.to_timedelta(((aligned - aligned.min()).dt.days // 7) * 7, unit="D")
    else:
        buckets = aligned
    rows = []
    for date, part in df.groupby(buckets):
        label = f"{part.date.min():%b %d} – {part.date.max():%b %d, %Y}"
        rows.append((date, calculate_metrics(part)[metric], label))
    return rows
