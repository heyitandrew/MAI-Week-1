import unittest
from streamlit.testing.v1 import AppTest


class DashboardTest(unittest.TestCase):
    def test_startup(self):
        app = AppTest.from_file("../app.py").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.title[0].value, "Campaign Dashboard")
