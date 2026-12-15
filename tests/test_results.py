"""Sanity checks for the committed results files.

These tests guard against the README/results drifting apart: the
confusion matrices must sum to the test-set size, the churn counts in
the SQL output must match the cleaned dataset size, and the headline
metrics must stay in a valid range.

Run:  python -m unittest discover -s tests
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class TestMetrics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.metrics = json.loads((ROOT / "results" / "metrics.json").read_text())

    def test_both_models_present(self):
        self.assertIn("logistic_regression", self.metrics)
        self.assertIn("random_forest", self.metrics)
        self.assertEqual(self.metrics["best_model"], "logistic_regression")

    def test_confusion_matrices_sum_to_test_set(self):
        # 20% stratified split of 7,032 cleaned rows -> 1,407 test rows.
        for name in ("logistic_regression", "random_forest"):
            cm = self.metrics[name]["confusion_matrix"]
            self.assertEqual(sum(sum(row) for row in cm), 1407, name)
            # 374 actual churners in the test set for both models.
            self.assertEqual(cm[1][0] + cm[1][1], 374, name)

    def test_metric_ranges(self):
        for name in ("logistic_regression", "random_forest"):
            for key in ("accuracy", "precision", "recall", "f1", "roc_auc"):
                value = self.metrics[name][key]
                self.assertGreaterEqual(value, 0.0, f"{name}.{key}")
                self.assertLessEqual(value, 1.0, f"{name}.{key}")

    def test_recall_matches_confusion_matrix(self):
        for name in ("logistic_regression", "random_forest"):
            cm = self.metrics[name]["confusion_matrix"]
            recall = cm[1][1] / (cm[1][0] + cm[1][1])
            self.assertAlmostEqual(recall, self.metrics[name]["recall"], places=3)


class TestSqlResults(unittest.TestCase):
    def test_overall_counts(self):
        text = (ROOT / "results" / "sql_results.txt").read_text()
        # Overall query: 7,032 customers, 1,869 churned, 26.58%.
        self.assertIn("7032", text)
        self.assertIn("1869", text)
        self.assertIn("26.58", text)


if __name__ == "__main__":
    unittest.main()
