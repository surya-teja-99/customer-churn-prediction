# Changelog

All notable changes to this project are documented here. Dates are when the
change landed on `main`.

## 2026-12-18
- README: churn-by-contract chart added under "Results at a glance" so the
  headline finding is visible without scrolling.

## 2026-12-16
- Docs: SQL analysis walkthrough (`docs/sql-analysis.md`) covering all seven
  queries in `analysis.sql` with their committed results.
- Build: `Makefile` with pipeline shortcuts (`make all`, `make train`,
  `make test`, and friends).
- Docs: `CONTRIBUTING.md` with setup, pipeline run order, and the rule that
  metric numbers must come from an actual run.

## 2026-12-15
- Tests: sanity checks for the committed results files
  (`tests/test_results.py`).
- Docs: model card (`docs/model-card.md`) with verified metrics, confusion
  matrices, and limitations.
- Docs: data dictionary (`docs/data-dictionary.md`) for all 21 columns of
  the cleaned dataset.

## 2026-12-11
- Release v1.0 published.
- README: results-at-a-glance summary, badges, business takeaway, related
  projects, confusion-matrix explanation, labelled charts, and a clarified
  run order.

## 2026-12-10
- Initial end-to-end project: IBM Telco data download and cleaning
  (7,043 -> 7,032 rows), SQL analysis, Logistic Regression and Random
  Forest models with 5-fold cross-validation, evaluation, and charts.
  Logistic Regression: ROC-AUC 0.8350, recall 0.7968. Random Forest:
  accuracy 0.7932, ROC-AUC 0.8201.
