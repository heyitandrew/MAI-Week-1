# Campaign dashboard

Compare spend, clicks, conversions and ROI across Overview, Platform Comparison, Campaign Details and Time Series. Share filters across views. Confirm the CSV schema and ROI definition before implementing calculations.

## Synthetic sample
Run python generate_mock_data.py to regenerate data/mock_campaigns.csv (seed 42).
Each row represents one campaign on one date. Spend and revenue are USD.
A conversion is a purchase. For this exercise ROI (%) = 100 × (total revenue − total spend) / total spend.
Return N/A for zero spend. The roi_pct column is a rounded row-level check only. Never average it.
With all filters cleared expect $396,849.76 spend, 320,380 clicks, 6,342 purchases and 63.87% ROI.
