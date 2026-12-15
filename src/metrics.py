"""Calculate metrics for any set of campaign rows."""


def ratio(numerator, denominator, scale=1):
    if denominator == 0:
        return None
    return scale * numerator / denominator


def calculate_metrics(df):
    spend = round(float(df.spend.sum()), 2)
    revenue = round(float(df.revenue.sum()), 2)
    clicks = int(df.clicks.sum())
    conversions = int(df.conversions.sum())
    return {
        "spend": spend,
        "clicks": clicks,
        "conversions": conversions,
        "revenue": revenue,
        "roi_pct": ratio(revenue - spend, spend, 100),
        "cpc": ratio(spend, clicks),
        "cpa": ratio(spend, conversions),
        "conversion_rate_pct": ratio(conversions, clicks, 100),
    }
