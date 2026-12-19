# Reproducibility guide

How to reproduce every number in this repo from a fresh clone, and what to
check if your numbers differ.

## Environment

- Python 3.12 (see the README badge).
- Dependencies are pinned by minimum version in `requirements.txt`:
  pandas >= 2.0, numpy >= 1.24, scikit-learn >= 1.3, matplotlib >= 3.7,
  seaborn >= 0.12. Install with `pip install -r requirements.txt`
  (or `make install`).
- XGBoost is optional: `src/train.py` uses it only if it is already
  installed. The committed results were produced without it.

## Determinism

- Train/test split: 80/20, stratified on `Churn`, `random_state=42`
  (`src/data_cleaning.py`) -> 5,625 train / 1,407 test rows.
- Logistic Regression and Random Forest both use `random_state=42`
  (`src/train.py`); cross-validation is 5-fold ROC-AUC.
- The only step that touches the network is `src/download_data.py`, which
  fetches the IBM Telco CSV from its public GitHub URL.

## Run order

```bash
python src/download_data.py   # data/Telco-Customer-Churn.csv (7,043 rows)
python src/data_cleaning.py   # data/cleaned.csv + X/y train/test splits
python src/train.py           # models/*.pkl + results/cv_scores.json
python src/evaluate.py        # results/metrics.json + results/metrics.md
python src/build_db.py        # data/churn.db for analysis.sql
```

`make all` runs the same sequence. `data/` and `models/` are gitignored,
so a fresh clone must run these steps to regenerate them; `results/` and
`images/` are committed so the headline numbers can be checked without
running anything.

## Expected outputs

| Check | Expected |
|---|---|
| Cleaned rows | 7,032 (11 blank-`TotalCharges` rows dropped) |
| Churn rate | 26.6% (1,869 of 7,032) |
| Features after one-hot encoding | 30 |
| Logistic Regression | accuracy 0.7264, recall 0.7968, ROC-AUC 0.8350 |
| Random Forest | accuracy 0.7932, recall 0.5000, ROC-AUC 0.8201 |
| CV ROC-AUC | Logistic Regression 0.8457 +/- 0.0192; Random Forest 0.8265 +/- 0.0138 |

`python -m unittest discover tests` checks the committed results files
against these values.

## If your numbers differ

1. Confirm the raw file has 7,043 rows; a truncated download changes
   everything downstream.
2. Check scikit-learn and pandas versions first — solver and encoding
   defaults occasionally shift between releases.
3. Make sure `src/data_cleaning.py` ran before `src/train.py`; training on
   a stale split is the most common cause of a mismatch.
4. Small differences in the fourth decimal can come from BLAS/threading
   variation in the Random Forest; the ranking of the two models and the
   business conclusions should not change.
