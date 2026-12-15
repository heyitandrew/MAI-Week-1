import unittest

import pandas as pd
from streamlit.testing.v1 import AppTest

from src.analytics import change, grouped, trend_data


class OverviewTests(unittest.TestCase):
    def test_trends_and_ranking(self):
        df = pd.read_csv("data/mock_campaigns.csv", parse_dates=["date"])
        weekly = trend_data(df, "Weekly", "conversions")
        self.assertEqual(max(row[1] for row in weekly), 473)
        self.assertEqual(sum(row[1] for row in weekly), 6342)
        january = df[df.date.dt.month == 1]
        monthly = trend_data(df, "Monthly", "roi_pct")
        self.assertEqual(len(monthly), 6)
        self.assertAlmostEqual(monthly[0][1], 100 * (january.revenue.sum()/january.spend.sum()-1))
        campaigns = grouped(df, ["platform", "campaign"])
        self.assertAlmostEqual(campaigns.roi_pct.max(), 212.14, places=2)

    def test_changes(self):
        self.assertEqual(change("roi_pct", 20, -10), "+30.00 pp")
        self.assertEqual(change("clicks", 15, 10), "+50.0%")
        self.assertIsNone(change("clicks", 15, 0))

    def test_controls(self):
        app = AppTest.from_file("../app.py").run(timeout=10)
        self.assertEqual(len(app.get("plotly_chart")), 9)
        self.assertIn("42% of conversions", app.info[0].value)
        app.toggle[0].set_value(True).run()
        self.assertIn("No complete", app.sidebar.info[0].value)
        app.segmented_control[0].set_value("30D").run()
        self.assertIn("360 records", app.markdown[0].value)
        self.assertIn("pp", app.metric[3].delta)
        app.selectbox[0].select("ROI").run()
        app.selectbox[1].select("Monthly").run()
        app.selectbox[2].select("Bottom 5").run()
        app.selectbox[3].select("Spend").run()
        self.assertFalse(app.exception)
        app.button[0].click().run()
        self.assertFalse(app.toggle[0].value)
        self.assertEqual(app.metric[0].value, "$396,849.76")
