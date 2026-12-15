"""Shared controls for all dashboard tabs."""
from datetime import timedelta

import streamlit as st


def reset_filters():
    # Streamlit runs this callback before drawing the widgets again.
    for key in ("dates", "platforms", "campaigns", "preset", "compare", "default_dates"):
        st.session_state.pop(key, None)


def restrict_selection(key, options):
    """Retain choices that still exist after a platform or file change."""
    previous = st.session_state.get(key, [])
    valid = [item for item in previous if item in options]
    if valid != previous:
        st.session_state[key] = valid


def set_dates(start, end):
    preset = st.session_state.preset
    if preset:
        first = start if preset == "All time" else max(start, end - timedelta(days=int(preset[:-1])-1))
        st.session_state.pop("dates", None)
        st.session_state.default_dates = (first, end)


def filter_data(df):
    start, end = df.date.min().date(), df.date.max().date()
    with st.sidebar:
        st.subheader(":blue[:material/analytics:] Campaigns")
        st.divider()
        st.markdown("**Filters**")
        st.session_state.setdefault("preset", "All time")
        initial = st.session_state.get("default_dates", (start, end))
        dates = st.date_input("Date range", initial, min_value=start,
                              max_value=end, key="dates", format="YYYY-MM-DD",
                              on_change=lambda: st.session_state.update(preset=None))
        st.segmented_control("Quick dates", ["7D", "30D", "90D", "All time"],
                             key="preset", width="stretch",
                             label_visibility="collapsed", on_change=set_dates, args=(start, end))
        platforms = sorted(df.platform.unique())
        restrict_selection("platforms", platforms)
        selected = st.multiselect("Platforms", platforms, key="platforms",
                                  placeholder="All platforms")
        if selected:
            df = df[df.platform.isin(selected)]

        campaigns = sorted(df.campaign.unique())
        restrict_selection("campaigns", campaigns)
        chosen = st.multiselect("Campaigns", campaigns, key="campaigns",
                                placeholder="All available campaigns")
        compare = st.toggle("Compare periods", key="compare", help="Compare Overview with the preceding equal number of days.")
        st.button("Reset filters", icon=":material/restart_alt:", on_click=reset_filters, width="stretch")

        st.caption("Simulated data · USD")
    if len(dates) != 2:
        st.info("Select both dates. For one day, choose the same date twice.")
        st.stop()
    if chosen:
        df = df[df.campaign.isin(chosen)]
    current = df[df.date.dt.date.between(*dates)]
    previous = None
    if compare:
        days = (dates[1] - dates[0]).days + 1
        prior_end = dates[0] - timedelta(days=1)
        prior_start = dates[0] - timedelta(days=days)
        prior = df[df.date.dt.date.between(prior_start, prior_end)]
        if prior.date.nunique() == days and current.date.nunique() == days:
            previous = prior
            st.sidebar.caption(f"Compared with {prior_start:%b %d, %Y} – {prior_end:%b %d, %Y}")
        else:
            st.sidebar.info("No complete comparison period. Try a shorter or later range.")
    return current, previous
