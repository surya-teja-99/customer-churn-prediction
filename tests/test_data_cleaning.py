"""Tests for src/data_cleaning.load_clean().

These need the raw dataset (data/Telco-Customer-Churn.csv), which is
gitignored, so they skip cleanly on a fresh clone until
src/download_data.py has run. They complement tests/test_results.py,
which checks the committed results files and always runs.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

RAW = ROOT / "data" / "Telco-Customer-Churn.csv"


@unittest.skipUnless(RAW.exists(), "raw dataset not downloaded yet")
class TestLoadClean(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from data_cleaning import load_clean

        cls.df = load_clean()

    def test_row_count_after_dropping_blank_total_charges(self):
        # 7,043 raw rows minus 11 with blank TotalCharges.
        self.assertEqual(len(self.df), 7032)

    def test_no_missing_total_charges(self):
        self.assertEqual(self.df["TotalCharges"].isna().sum(), 0)
        self.assertTrue(self.df["TotalCharges"].dtype.kind in "fi")

    def test_churn_is_binary_with_expected_rate(self):
        self.assertEqual(set(self.df["Churn"].unique()), {0, 1})
        self.assertEqual(int(self.df["Churn"].sum()), 1869)
        self.assertAlmostEqual(self.df["Churn"].mean(), 0.2658, places=3)

    def test_customer_id_still_present_before_encoding(self):
        # load_clean keeps customerID; main() drops it before encoding.
        self.assertIn("customerID", self.df.columns)
        self.assertEqual(self.df["customerID"].nunique(), len(self.df))


if __name__ == "__main__":
    unittest.main()
