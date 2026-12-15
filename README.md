# Campaign Dashboard · Week 1

On the configured Mac, double-click Start.command to launch the dashboard.
Press Control+C in Terminal to stop it.

## Fresh installation
Run these commands from the project folder with Python 3.10 installed.

```sh
python3 -m venv .venv  # Create an isolated Python environment
source .venv/bin/activate  # Use that environment in this terminal
python -m pip install -r requirements.txt  # Install the dashboard packages
python -m unittest discover -s tests  # Test calculations, CSV validation and the dashboard
python -m streamlit run app.py  # Launch the local server
```

app.py displays the four KPIs, dataset summary and first ten rows. The .streamlit folder configures local access.
Keep source CSVs in data/ and calculation modules in src/.
Git ignores local CSVs and the virtual environment. The portable archive
requires a fresh installation. The startup test uses built-in unittest.

The ZIP includes sample data. For a Git checkout without the CSV, run
`python generate_mock_data.py` before testing. This replaces the sample file.
On each rerun, Streamlit reads the file and reuses the parsed table if the
contents are unchanged. To check the app manually, compare the four cards
with REQUIREMENTS.md and confirm the first preview row shows Google Ads
on January 1, 2026 with $329.40 spend.

## Cycle 3 walkthrough
Open the sidebar and select Google Ads, then Google Ads - New Arrivals.
Choose January 1, 2026 twice to select one day. Expect $329.40 spend,
175 clicks, 5 conversions and 69.23% ROI. Switch tabs to verify each view
has one matching record. Reset filters restores 2,172 records.
The three comparison and detail tabs currently show grouped record counts.

## Cycle 4 · Overview
Select All time. Weekly conversions should peak at 473. Google Ads should
account for 42% of conversions on 35% of spend. Choose 30D and turn on
Compare periods to compare June with May 2–31. Hover over the dashed line
to see the original dates. Use Reset filters to restore the full sample.
The expandable preview below the rankings retains the first ten records.

## Cycle 5A · Platform Comparison
Select 30D and verify June shows 360 records. Select All time and check
Google Ads leads ROI at 99.60%. Switch the scatter axes to clicks and
CPA, then download the scorecard. Percentage columns are in percentage
points (63.87 represents 63.87%). Undefined ratios export as blank cells.
