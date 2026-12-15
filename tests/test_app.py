import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest


class DashboardTest(unittest.TestCase):
    def test_sample_dashboard(self):
        app = AppTest.from_file("../app.py").run(timeout=10)
        self.assertFalse(app.exception)
        self.assertFalse(app.error)
        self.assertEqual(app.title[0].value, "Marketing Performance")
        self.assertEqual([card.value for card in app.tabs[0].metric],
                         ["$396,849.76", "320,380", "6,342", "63.87%"])
        self.assertIn("2,172 records · 4 platforms · 12 campaigns", app.markdown[0].value)
        self.assertEqual(app.dataframe[0].value.shape, (10, 9))

    def test_invalid_data_hides_metrics(self):
        with patch("src.data_loader.load_data", side_effect=ValueError("Missing columns")):
            app = AppTest.from_file("../app.py").run(timeout=10)
        self.assertFalse(app.exception)
        self.assertEqual(app.error[0].value, "Missing columns")
        self.assertFalse(app.metric)
