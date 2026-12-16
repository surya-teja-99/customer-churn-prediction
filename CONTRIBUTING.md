# Contributing

Thanks for your interest in this project. It is a small, end-to-end data
science project: IBM Telco churn data (7,043 raw rows, 7,032 after
cleaning), SQL analysis in `analysis.sql`, and Logistic Regression /
Random Forest models in `src/`.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the pipeline in order

The scripts depend on each other's output, so run them in this order:

```bash
python src/download_data.py   # data/Telco-Customer-Churn.csv
python src/data_cleaning.py   # data/cleaned.csv + train/test splits
python src/train.py           # models/*.pkl + results/cv_scores.json
python src/evaluate.py        # results/metrics.json/.md + images/
python src/build_db.py        # data/churn.db (table: customers)
sqlite3 data/churn.db < analysis.sql
```

`data/` and `models/` are gitignored; a fresh clone regenerates them with
the steps above.

## Before opening a pull request

- Run the tests: `python -m unittest discover -s tests -v`
  (they check the committed results files and need no downloaded data).
- If you change a model, feature, or split, re-run the full pipeline and
  commit the regenerated `results/` and `images/` files. Do not edit
  metric numbers by hand — they must come from an actual run.
- Keep changes small and focused: one improvement per pull request.
- Describe what you changed and how you verified it in the PR body.

## Reporting issues

Open an issue with the command you ran, the full error output, and your
Python version (`python --version`). The project is verified on
Python 3.12.
