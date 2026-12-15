# Campaign dashboard

Compare spend, clicks, conversions and ROI across Overview, Platform Comparison, Campaign Details and Time Series. Share filters across views. Confirm the CSV schema and ROI definition before implementing calculations.

## Synthetic sample
Run python generate_mock_data.py to regenerate data/mock_campaigns.csv (seed 42).
Each row represents one campaign on one date. Spend and revenue are USD.
A conversion is a purchase. For this exercise ROI (%) = 100 × (total revenue − total spend) / total spend.
Return N/A for zero spend. The roi_pct column is a rounded row-level check only. Never average it.
With all filters cleared expect $396,849.76 spend, 320,380 clicks, 6,342 purchases and 63.87% ROI.

## Cycle 2
Require date (YYYY-MM-DD), platform, campaign, impressions, clicks, conversions,
spend, revenue and roi_pct. Trim surrounding whitespace. Stop and explain
errors rather than discarding rows. Campaigns are unique per platform and
date. Counts must be nonnegative whole numbers with impressions >= clicks
>= conversions. USD amounts must be nonnegative. Check the row ROI to
two decimal places when spend is positive. Ignore ROI when spend is zero.
Compute CPC as spend / clicks, CPA as spend / conversions and conversion
rate (%) as 100 × conversions / clicks. Undefined ratios display as N/A.
Show spend, clicks, conversions and ROI, dataset coverage and the first ten rows.

## Cycle 3
Apply one inclusive date range and shared platform and campaign filters
before computing metrics or displaying any tab. Empty lists include all
available options. Drop invalid campaign selections when platforms change.
Reset restores all records. Show guidance for incomplete dates or no matches.

## Cycle 4
The Overview displays KPI cards, a data-driven insight, trend and platform
charts, campaign rankings and efficiency measures. Quick ranges end at
the latest CSV date. Comparisons require daily coverage in both ranges.
Weeks start at the selection start. For comparisons shift prior dates forward
by the selection length before grouping, including for calendar months.
The dashed ROI benchmark uses total spend and revenue. Omit undefined
ROI from ROI rankings. The other tabs retain Cycle 3 counts.

## Cycle 5A
Compare platforms within the shared selection. Compute portfolio ratios
from totals. Bubble area represents conversions with a minimum visible
marker size. Compare mean platform investment or traffic against the
portfolio ROI, conversion rate or CPA. Show spend, conversion and revenue
shares, two efficiency charts and a sortable downloadable scorecard.

## Cycles 5B–7
Use shared filters throughout. Offer a sortable campaign table and a
single-campaign performance chart. Support daily, weekly and monthly
platform or combined trends. Export the filtered campaign and time reports.
Show undefined ratios as N/A and include an accessible glossary. Test
the packaged sample and preserve the original CSV. Distribution is local.
