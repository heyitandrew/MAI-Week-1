from io import StringIO
import unittest

import pandas as pd
from streamlit.testing.v1 import AppTest

from src.platform_metrics import summarize, shares, scorecard
from src.platform_charts import scatter


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.df = pd.read_csv("data/mock_campaigns.csv")

    def test_portfolio_and_export(self):
        data, total = summarize(self.df)
        self.assertEqual(data.CPA.idxmin(), "Google Ads")
        self.assertEqual(data.Clicks.idxmax(), "TikTok")
        for value in shares(data, total).sum():
            self.assertAlmostEqual(value, 100)
        csv = scorecard(data, total).to_csv(index=False, float_format="%.2f")
        table = pd.read_csv(StringIO(csv)).set_index("Platform")
        self.assertEqual(table.at["Total", "ROI"], 63.87)
        self.assertEqual(table.at["Total", "CPA"], 62.57)
        self.assertEqual(table.at["Total", "Conversions"], 6342)
        self.assertAlmostEqual(table.iloc[:-1].Spend.sum(), 396849.76)

    def test_undefined_ratios(self):
        data, total = summarize(self.df.assign(spend=0, conversions=0, revenue=0))
        self.assertTrue(shares(data, total).isna().all().all())
        self.assertIsNone(scatter(data, total, "Spend", "CPA"))
        self.assertTrue(scorecard(data, total).ROI.isna().all())

    def test_filtered_charts(self):
        app = AppTest.from_file("../app.py").run(timeout=10)
        app.multiselect[0].set_value(["Instagram", "TikTok"]).run()
        tab = app.tabs[1]
        tab.selectbox[0].select("Clicks").run()
        app.tabs[1].selectbox[1].select("CPA").run()
        self.assertFalse(app.exception)
        tab = app.tabs[1]
        self.assertEqual(len(tab.get("plotly_chart")), 4)
        table = tab.dataframe[0].value
        self.assertEqual(list(table.Platform), ["Instagram", "TikTok", "Total"])
        self.assertEqual(table.iloc[-1].Conversions, 2205)
