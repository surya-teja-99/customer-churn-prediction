# Customer Churn Prediction — Telecom

![Python](https://img.shields.io/badge/python-3.12-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)
![Dataset: IBM Telco](https://img.shields.io/badge/dataset-IBM%20Telco%20Churn-lightgrey)

**Results at a glance:** Logistic Regression catches **79.7% of churners**
(ROC-AUC **0.8350**) on 7,032 real telecom customers. Month-to-month
contracts churn at **42.7%** vs **2.9%** for two-year contracts — the
biggest lever is getting new, month-to-month customers onto longer
contracts.

![Churn rate by contract type — month-to-month 42.7% vs two-year 2.9%](images/churn_by_contract.png)

Can we spot which telecom customers are about to leave, early enough to do
something about it? That is the question this project answers, using real
customer data and two straightforward, explainable models.

## The problem

Acquiring a new customer costs far more than keeping an existing one. For a
telecom company, churn — customers cancelling their service — is one of the
most expensive problems there is. If the company can flag at-risk customers
in advance, it can offer them a better plan, a discount, or support before
they walk away.

This project predicts whether a customer will churn, based on their contract,
services, billing, and how long they have been a customer.

## Data

**Source:** IBM Telco Customer Churn dataset —
https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv

- **7,043 customers** in the raw file, **7,032** after cleaning
- 21 columns: demographics, services (internet, phone, streaming, tech
  support), contract type, billing, tenure, monthly/total charges, and the
  target, `Churn`
- **Overall churn rate: 26.6%** (1,869 of 7,032 customers)

The dataset is downloaded by `src/download_data.py`. It is real, public data
— no synthetic data was used anywhere in this project.

## What I found in the data (SQL + charts)

A few patterns stand out, and they make business sense:

| Segment | Churn rate |
|---|---|
| Month-to-month contract | **42.7%** |
| One-year contract | 11.3% |
| Two-year contract | 2.9% |
| Fiber optic internet | 41.9% |
| DSL internet | 19.0% |
| No internet service | 7.4% |
| Tenure 0–12 months | **47.7%** |
| Tenure 49+ months | 9.5% |
| Electronic check payment | 45.3% |
| Credit card (automatic) | 15.3% |

Short contracts, new customers, fiber optic, and manual payment are the
biggest risk factors. Churned customers also pay more per month on average
($74.44 vs $61.31) but have lower lifetime totals — they leave early.

Full queries are in `analysis.sql` and the output in `results/sql_results.txt`.

## Methods

1. **Cleaning** (`src/data_cleaning.py`) — `TotalCharges` was stored as text
   and blank for 11 customers with tenure 0; it was coerced to numeric and
   those rows dropped. `customerID` was dropped, `Churn` mapped to 0/1, and
   categorical columns one-hot encoded (30 features).
2. **Split** — 80/20 train/test, stratified on churn, `random_state=42`
   (5,625 train / 1,407 test).
3. **Models** (`src/train.py`) — Logistic Regression (scaled,
   `class_weight='balanced'`) and Random Forest (300 trees,
   `class_weight='balanced_subsample'`), each with 5-fold cross-validation.
   XGBoost is tried only if installed; it was not installed in this run.
4. **Evaluation** (`src/evaluate.py`) — accuracy, precision, recall, F1,
   ROC-AUC, confusion matrix, and classification reports on the held-out
   test set.

## Results

Test set: 1,407 customers (20% held out, stratified). All numbers below are
from the actual run — see `results/metrics.json` and `results/metrics.md`.

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | CV ROC-AUC |
|---|---|---|---|---|---|---|
| **Logistic Regression** | 0.7264 | 0.4909 | **0.7968** | **0.6075** | **0.8350** | 0.8457 ± 0.0192 |
| Random Forest | **0.7932** | **0.6426** | 0.5000 | 0.5624 | 0.8201 | 0.8265 ± 0.0138 |

**Best model by ROC-AUC: Logistic Regression.**

There is a real trade-off here, and it matters for the business: Random
Forest is more accurate overall, but it only catches 50% of churners.
Logistic Regression catches 79.7% of them, at the cost of more false alarms
(309 false positives for Logistic Regression, vs 104 for Random Forest).
For churn, missing a customer who is about to
leave is usually the more expensive mistake, so recall matters — that is why
Logistic Regression is the recommended model here, not just because its
ROC-AUC is slightly higher.

### Reading the confusion matrix (test set, 1,407 customers)

Rows are what actually happened, columns are what the model predicted:

| | Predicted: stayed | Predicted: churned |
|---|---|---|
| **Actually stayed** | **724** (Logistic Regression) / 929 (Random Forest) | **309** / 104 false alarms |
| **Actually churned** | **76** / 187 missed churners | **298** / 187 correctly caught |

Logistic Regression misses only 76 of the 374 real churners, while Random
Forest misses 187 — half of them. That is why Logistic Regression is the
recommended model for retention work, even though Random Forest is more
accurate overall: a missed churner is a customer lost with no chance to
intervene, while a false alarm only costs a cheap retention offer.

Top drivers (Random Forest feature importance, `images/feature_importance.png`):
tenure, monthly charges, total charges, and month-to-month contract.

### What to do with it

- **Prioritise** month-to-month customers in their first year, especially
  on fiber optic and paying by electronic check — that is where churn
  concentrates.
- **Intervene early:** a retention offer (longer contract, discount, or
  support call) before they leave, not after.
- **Keep the offer cheap:** about half of the customers flagged by the
  best model do not actually churn, so the offer has to be worth it even
  when it goes to someone who would have stayed anyway.

## Charts

### Churn rate by contract type

![Churn rate by contract type](images/churn_by_contract.png)

### Tenure distribution by churn

![Tenure distribution by churn](images/tenure_distribution.png)

### ROC curves for both models

![ROC curves for both models](images/roc_curve.png)

### Confusion matrix, best model (Logistic Regression)

![Confusion matrix, best model](images/confusion_matrix.png)

### Top 12 features, Random Forest

![Top 12 features, Random Forest](images/feature_importance.png)

## Project structure

```
customer-churn-prediction/
├── README.md
├── requirements.txt
├── analysis.sql            # 7 SQL queries on the cleaned data
├── data/
│   ├── Telco-Customer-Churn.csv   # raw download (gitignored)
│   ├── cleaned.csv                # 7,032 rows after cleaning
│   └── churn.db                   # SQLite database built from cleaned.csv
├── src/
│   ├── download_data.py
│   ├── data_cleaning.py
│   ├── train.py
│   ├── evaluate.py
│   └── build_db.py
├── models/                 # trained models (.pkl, gitignored)
├── results/
│   ├── metrics.json
│   ├── metrics.md
│   ├── cv_scores.json
│   └── sql_results.txt
└── images/                 # charts
```

## How to run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python src/download_data.py
python src/data_cleaning.py
python src/train.py
python src/evaluate.py
python src/build_db.py
sqlite3 data/churn.db < analysis.sql
```

Python 3.12, pandas, scikit-learn, matplotlib, and seaborn. Verified
end-to-end in a clean virtual environment.

Note: the raw/cleaned data in `data/` and the trained models in `models/`
are gitignored and not committed, so a fresh clone has neither. Run the
commands above in order to regenerate both: `src/download_data.py` fetches
the raw data, `src/data_cleaning.py` creates the cleaned data and the
train/test splits (`data/X_train.csv` and `data/y_train.csv`) that
`src/train.py` reads, and `src/train.py` then trains and saves the models.
Skipping `src/data_cleaning.py` will leave `src/train.py` without its input
files, so do not run `src/train.py` straight after the download.

## Limitations

- This is one company's historical data; the patterns may not transfer to
  another telecom or another market.
- The models use only the columns in the dataset — there is no usage data,
  no customer-service history, and no pricing experiments.
- Churn is imbalanced (26.6%), so precision is modest: about half of the
  customers flagged by the best model do not actually churn. Any retention
  offer should be cheap enough that false alarms are acceptable.
- XGBoost was not installed in this environment, so it was not evaluated.
  It may do slightly better, and is a natural next step.

## Author

**Surya Teja Gunnam** — MS Computer Science, Stevens Institute of
Technology (Jan 2024); BSc Computer Science, Bharath Institute of Higher
Education and Research (2022).
GitHub: https://github.com/surya-teja-99

## Related projects

- [DriftWatch](https://github.com/surya-teja-99/DriftWatch) — lightweight ML drift and data-quality monitor for tabular models (PSI, KS statistic, missing/range/unseen-category checks). Use it to check whether the data a churn model is seeing now has drifted from the data it was trained on.
- [ChurnDataPipeline](https://github.com/surya-teja-99/ChurnDataPipeline) — daily ML data pipeline for churn prediction: CSV ingest, cleaning, a validation gate, and training that only runs when data quality passes.
