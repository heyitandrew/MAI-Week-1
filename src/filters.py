"""Shared controls for all dashboard tabs."""
import streamlit as st


def reset_filters():
    # Streamlit runs this callback before drawing the widgets again.
    for key in ("dates", "platforms", "campaigns"):
        st.session_state.pop(key, None)


def restrict_selection(key, options):
    """Retain choices that still exist after a platform or file change."""
    previous = st.session_state.get(key, [])
    valid = [item for item in previous if item in options]
    if valid != previous:
        st.session_state[key] = valid


def filter_data(df):
    start, end = df.date.min().date(), df.date.max().date()
    with st.sidebar:
        st.header("Filters")
        st.caption("Applies to all four views. Leave a list empty to include all options.")
        dates = st.date_input("Date range", (start, end), min_value=start,
                              max_value=end, key="dates", format="YYYY-MM-DD")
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
        st.button("Reset filters", on_click=reset_filters, width="stretch")

    if len(dates) != 2:
        st.info("Select both dates. For one day, choose the same date twice.")
        st.stop()
    if chosen:
        df = df[df.campaign.isin(chosen)]
    return df[df.date.dt.date.between(*dates)]
