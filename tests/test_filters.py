import unittest
from datetime import date
from unittest.mock import patch

import pandas as pd
from streamlit.testing.v1 import AppTest


class FilterTests(unittest.TestCase):
    def setUp(self):
        self.app = AppTest.from_file("../app.py").run(timeout=10)

    def check_views(self, expected):
        app = self.app
        self.assertFalse(app.exception)
        self.assertEqual([tab.label for tab in app.tabs], [
            "Overview", "Platform Comparison", "Campaign Details", "Time Series"])
        self.assertIn(f"{expected:,} record", app.markdown[0].value)
        score = app.tabs[1].dataframe[0].value
        self.assertEqual(score.iloc[-1]["Clicks"], int(app.metric[1].value.replace(",", "")))
        for tab in app.tabs[2:]:
            self.assertEqual(tab.dataframe[0].value.Records.sum(), expected)

    def test_platforms_campaigns_and_reset(self):
        app = self.app
        app.multiselect[0].set_value(["Google Ads", "TikTok"]).run()
        self.check_views(1086)
        self.assertEqual(len(app.multiselect[1].options), 6)
        google = "Google Ads - New Arrivals"
        app.multiselect[1].set_value([google, "TikTok - Cart Recovery"]).run()
        self.check_views(362)
        app.multiselect[0].set_value(["Google Ads"]).run()
        self.assertEqual(app.multiselect[1].value, [google])
        self.check_views(181)
        day = date(2026, 1, 1)
        app.date_input[0].set_value((day, day)).run()
        self.check_views(1)
        self.assertEqual([m.value for m in app.tabs[0].metric], ["$329.40", "175", "5", "69.23%"])
        app.button[0].click().run()
        self.check_views(2172)
        self.assertEqual(app.metric[0].value, "$396,849.76")
        self.assertEqual(app.multiselect[1].value, [])

    def test_partial_then_inclusive_range(self):
        app = self.app
        app.date_input[0].set_value((date(2026, 1, 1),)).run()
        self.assertTrue(app.info)
        self.assertFalse(app.metric)
        app.date_input[0].set_value((date(2026, 1, 1), date(2026, 1, 2))).run()
        self.check_views(24)

    def test_no_matching_records(self):
        day = date(2026, 2, 1)
        data = pd.read_csv("data/mock_campaigns.csv", parse_dates=["date"])
        with patch("src.data_loader.load_data", return_value=data[data.date.dt.date != day]):
            self.app.date_input[0].set_value((day, day)).run()
            self.assertIn("No matching records", self.app.info[0].value)
            self.assertFalse(self.app.metric)
