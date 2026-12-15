# Marketing Performance
MAI Week 1 · Andrew Chang

This Streamlit dashboard compares paid advertising for a fictional running
store from January through June 2026. All 2,172 daily campaign records
are simulated. No account or API key is required.

## Run the app
On the configured Mac, double-click Start.command. To start from the ZIP,
extract it and open Terminal in the campaign-dashboard folder. With Python
3.10 installed, run the following commands.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed in Terminal. Stop the server with Control+C.
Run `python -m unittest discover -s tests` in the activated environment.
The ZIP includes data/mock_campaigns.csv. A fresh Git checkout excludes
local CSVs. Use `python generate_mock_data.py` to recreate the sample from
seed 42 if missing. This command overwrites the sample.

## Three-minute walkthrough
1. Open Overview with All time selected. Check $396,849.76 in spend,
   320,380 clicks, 6,342 conversions and 63.87% ROI. Select 30D and
   Compare periods to see June against May 2–31. This toggle affects Overview.
2. Reset filters and open Platform Comparison. Google Ads has 41.7% of
   conversions on 34.5% of spend. Change the scatter axes to Clicks and CPA.
3. In Campaign Details inspect Google Ads · Cart Recovery. Its 836 purchases
   and 212.14% ROI reflect the full six months. Sort by ROI to find campaigns
   below break-even. Download CSV exports all campaigns in the shared filters.
4. In Time Series choose Combined and Weekly conversions. Look for 473
   conversions during the May promotion. Switch to Monthly and By platform.
   The period table and its download follow the grouping choices.

## Interpreting the data
Sidebar dates include both endpoints. Empty lists include all options.
Weekly windows start on the first matching date. Partial weeks and months
can have fewer observations. Each conversion represents a purchase.
ROI uses ad spend alone and excludes product and operating costs. Ratios
use group totals. Undefined values export as blank cells. Percentages
are already scaled, so 63.87 means 63.87%. See the sidebar glossary for
formulas. Historical performance does not predict incremental returns.

## Project guide
app.py assembles the tabs. src/data_loader.py validates the input and
src/period_filters.py supplies the shared selection. src/metrics.py and
src/platform_metrics.py calculate metrics. The view files handle display.
src/reporting.py provides formatted tables, downloads and definitions.
tests/ contains calculation, input validation and Streamlit interaction tests.
