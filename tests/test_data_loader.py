import unittest

import pandas as pd

from src.data_loader import load_data

HEADER = b"date,platform,campaign,impressions,clicks,conversions,spend,revenue,roi_pct\n"
ROW = b"2026-01-01, Ads ,Test,20,10,2,5,8,60\n"


class LoaderTests(unittest.TestCase):
    def test_clean_and_refresh(self):
        first = load_data(HEADER + ROW)
        self.assertEqual(first.platform[0], "Ads")
        self.assertEqual(first.date[0], pd.Timestamp("2026-01-01"))
        self.assertEqual(first.clicks[0], 10)
        changed = load_data(HEADER + ROW.replace(b",10,", b",11,"))
        self.assertEqual(changed.clicks[0], 11)

    def test_zero_spend(self):
        data = load_data(HEADER + ROW.replace(b"5,8,60", b"0,0,"))
        self.assertTrue(pd.isna(data.roi_pct[0]))

    def test_reject_invalid_files(self):
        for content, reason in [
            (b"", "nonempty"), (HEADER, "no campaign"),
            (b"date\n2026-01-01", "Missing columns"),
            (HEADER + ROW + ROW, "Duplicate"),
        ]:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                load_data(content)

    def test_bad_rows(self):
        for old, new, reason in [
            (b"01-01", b"02-31", "Invalid date"),
            (b"Test", b" ", "Missing campaign"),
            (b",5,", b",-5,", "Negative spend"),
            (b",10,", b",text,", "Invalid number"),
            (b",10,", b",10.5,", "whole numbers"),
            (b",10,", b",21,", "Clicks exceed"),
            (b",2,", b",11,", "Conversions exceed"),
            (b",60", b",70", "ROI disagrees"),
        ]:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                load_data(HEADER + ROW.replace(old, new))
