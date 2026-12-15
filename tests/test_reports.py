import unittest

import pandas as pd
from streamlit.testing.v1 import AppTest

from src.campaign_view import campaign_table
from src.time_view import time_table


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.df = pd.read_csv("data/mock_campaigns.csv", parse_dates=["date"])

    def test_campaigns(self):
        result = campaign_table(self.df)
        self.assertEqual(len(result), 12)
        self.assertEqual(result.iloc[0].Campaign, "Google Ads - Cart Recovery")
        self.assertEqual(result.iloc[0].Conversions, 836)
        self.assertEqual((result.ROI < 0).sum(), 1)

    def test_windows(self):
        for interval, count in [("Daily",181), ("Weekly",26), ("Monthly",6)]:
            for split in (True, False):
                result = time_table(self.df, interval, split)
                self.assertEqual(len(result), count * (4 if split else 1))
                self.assertEqual(result.Conversions.sum(), 6342)
                self.assertAlmostEqual(result.Spend.sum(), 396849.76)
                self.assertEqual(result.End.max(), self.df.date.max())
                self.assertTrue(((result.ROI - (result.Revenue / result.Spend - 1)*100).abs() < .00001).all())

    def test_controls(self):
        app = AppTest.from_file("../app.py").run(timeout=10)
        app.tabs[3].selectbox[1].select("Monthly").run()
        app.tabs[3].selectbox[2].select("Combined").run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.tabs[3].dataframe[0].value), 6)
        app.multiselect[1].set_value(["TikTok - Trail Running"]).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.tabs[2].dataframe[0].value.iloc[0].Platform, "TikTok")
