"""Validate a CSV snapshot without changing the source file."""
from io import BytesIO

import pandas as pd
import streamlit as st

COUNTS = ["impressions", "clicks", "conversions"]
COLUMNS = ["date", "platform", "campaign", *COUNTS, "spend", "revenue", "roi_pct"]


@st.cache_data(show_spinner=False)
def load_data(contents: bytes) -> pd.DataFrame:
    # Passing the actual bytes makes a file edit invalidate the cached result.
    try:
        df = pd.read_csv(BytesIO(contents), dtype=str, skip_blank_lines=False)
    except (ValueError, UnicodeError) as error:
        raise ValueError("Check that the file is a nonempty UTF-8 CSV with a header.") from error

    missing = [name for name in COLUMNS if name not in df]
    if missing:
        raise ValueError("Missing columns: " + ", ".join(missing))
    if df.empty:
        raise ValueError("The CSV has a header but no campaign records.")
    if not isinstance(df.index, pd.RangeIndex):
        raise ValueError("Check for rows with more values than column names.")

    errors = []

    def flag(mask, reason):
        rows = df.index[mask] + 2  # Header occupies row 1.
        if len(rows):
            examples = ", ".join(map(str, rows[:5]))
            errors.append(f"{reason} ({len(rows)} affected, first rows: {examples})")

    for name in COLUMNS:
        df[name] = df[name].str.strip().replace("", pd.NA)
        if name != "roi_pct":
            flag(df[name].isna(), f"Missing {name}")

    dates = pd.to_datetime(df.date, format="%Y-%m-%d", errors="coerce")
    flag(df.date.notna() & dates.isna(), "Invalid date, use YYYY-MM-DD")
    df["date"] = dates
    flag(df.duplicated(["date", "platform", "campaign"], keep=False),
         "Duplicate platform, campaign and date")

    for name in [*COUNTS, "spend", "revenue", "roi_pct"]:
        values = pd.to_numeric(df[name], errors="coerce")
        flag(df[name].notna() & (values.isna() | values.abs().eq(float("inf"))),
             f"Invalid number in {name}")
        if name != "roi_pct":
            flag(values < 0, f"Negative {name}")
        if name in COUNTS:
            flag(values % 1 != 0, f"Expected whole numbers in {name}")
        df[name] = values

    flag(df.clicks > df.impressions, "Clicks exceed impressions")
    flag(df.conversions > df.clicks, "Conversions exceed clicks")
    expected = 100 * (df.revenue - df.spend) / df.spend.where(df.spend > 0)
    flag((df.spend > 0) & df.roi_pct.isna(), "Missing ROI for positive spend")
    flag((df.roi_pct - expected).abs() > 0.005001, "ROI disagrees with spend and revenue")
    if errors:
        raise ValueError("Fix the CSV before calculating totals. " + " • ".join(errors))

    df.loc[df.spend == 0, "roi_pct"] = float("nan")
    return df
