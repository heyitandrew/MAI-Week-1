import streamlit as st

from src.platform_metrics import display
from src.reporting import FIELDS, HELP, report_table, show_table
from src.time_view import history, time_table


def campaign_table(df):
    data = df.assign(Platform=df.platform, Campaign=df.campaign)
    return report_table(data, ["Platform","Campaign"]).sort_values(
        "ROI", ascending=False, na_position="last").reset_index(drop=True)


def render_campaigns(df):
    table = campaign_table(df)
    with st.container(border=True):
        st.markdown("**Campaign performance**")
        losses = int((table.ROI < 0).sum())
        st.caption(f"{losses} of {len(table)} campaigns below break-even on ad spend. "
                   "Click a column heading to sort. N/A indicates an undefined ratio.")
        show_table(table, "campaign-details.csv")
    with st.container(border=True):
        a,b = st.columns([2,1])
        labels = { (r.Platform,r.Campaign): r.Platform+" · "+r.Campaign.removeprefix(r.Platform+" - ")
                   for r in table.itertuples() }
        selected = a.selectbox("Inspect a campaign", list(labels), format_func=labels.get)
        metric = b.selectbox("Campaign trend", FIELDS, index=2)
        platform, campaign = selected
        focus = df[(df.platform==platform) & (df.campaign==campaign)]
        row = table[(table.Platform==platform) & (table.Campaign==campaign)].iloc[0]
        for col, field in zip(st.columns(4), FIELDS[:4]):
            col.metric(field, display(field,row[field]), help=HELP.get(field), border=True)
        interval = "Daily" if focus.date.nunique() <= 31 else "Weekly"
        periods = time_table(focus, interval, False)
        st.caption(f"{interval} performance · {len(focus)} recorded days")
        if periods[metric].notna().any():
            st.plotly_chart(history(periods,metric), key="campaign_history", theme=None, width="stretch")
        else:
            st.info("This metric is undefined for this campaign. Try another measure.")
