import unittest

import pandas as pd

from src.metrics import calculate_metrics


class MetricTests(unittest.TestCase):
    def test_ratios_use_totals(self):
        df = pd.DataFrame({
            "spend": [100, 10000], "revenue": [200, 11000],
            "clicks": [20, 990], "conversions": [2, 99],
            "roi_pct": [100, 10],
        })
        actual = calculate_metrics(df)
        self.assertEqual(actual, dict(spend=10100, revenue=11200, clicks=1010,
                                     conversions=101, roi_pct=110000/10100,
                                     cpc=10, cpa=100, conversion_rate_pct=10))

    def test_zero_denominators(self):
        df = pd.DataFrame(dict(spend=[0], revenue=[0], clicks=[0], conversions=[0]))
        for rows in [df, df.head(0)]:
            results = calculate_metrics(rows)
            for key in ["roi_pct", "cpc", "cpa", "conversion_rate_pct"]:
                self.assertIsNone(results[key])

    def test_no_purchases(self):
        df = pd.DataFrame(dict(spend=[5], revenue=[0], clicks=[2], conversions=[0]))
        results = calculate_metrics(df)
        self.assertIsNone(results["cpa"])
        self.assertEqual(results["roi_pct"], -100)
        self.assertEqual(results["conversion_rate_pct"], 0)
