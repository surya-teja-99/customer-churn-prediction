"""Score one customer with a trained churn model.

Usage:
    python src/predict.py --tenure 2 --monthly-charges 85.5 \
        --total-charges 171 --contract "Month-to-month" \
        --internet-service "Fiber optic" --payment-method "Electronic check"

The model files in models/ and the encoded feature columns in
data/X_train.csv are produced by src/data_cleaning.py and src/train.py,
so run the pipeline first (see docs/reproducibility.md). Only the
features given on the command line are set; every other one-hot column
defaults to 0, which corresponds to the reference category dropped
during encoding (drop_first=True).
"""
import argparse
import pickle
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent


def build_row(columns, args) -> pd.DataFrame:
    row = {col: 0 for col in columns}
    row["tenure"] = args.tenure
    row["MonthlyCharges"] = args.monthly_charges
    row["TotalCharges"] = args.total_charges
    row["SeniorCitizen"] = int(args.senior_citizen)
    for prefix, value in [
        ("Contract", args.contract),
        ("InternetService", args.internet_service),
        ("PaymentMethod", args.payment_method),
    ]:
        col = f"{prefix}_{value}"
        if col in row:
            row[col] = 1
        # If the column is absent, the value is the dropped reference
        # category (e.g. Month-to-month, DSL, Bank transfer), so all
        # of that group's columns correctly stay 0.
    return pd.DataFrame([row], columns=columns)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="logistic_regression",
                        choices=["logistic_regression", "random_forest"])
    parser.add_argument("--tenure", type=int, required=True,
                        help="months with the company")
    parser.add_argument("--monthly-charges", type=float, required=True)
    parser.add_argument("--total-charges", type=float, required=True)
    parser.add_argument("--senior-citizen", action="store_true")
    parser.add_argument("--contract", default="Month-to-month",
                        choices=["Month-to-month", "One year", "Two year"])
    parser.add_argument("--internet-service", default="Fiber optic",
                        choices=["DSL", "Fiber optic", "No"])
    parser.add_argument("--payment-method", default="Electronic check",
                        choices=["Bank transfer (automatic)",
                                 "Credit card (automatic)",
                                 "Electronic check", "Mailed check"])
    args = parser.parse_args()

    columns = pd.read_csv(ROOT / "data" / "X_train.csv", nrows=0).columns.tolist()
    with open(ROOT / "models" / f"{args.model}.pkl", "rb") as f:
        model = pickle.load(f)

    proba = float(model.predict_proba(build_row(columns, args))[0, 1])
    label = "likely to churn" if proba >= 0.5 else "likely to stay"
    print(f"{args.model}: churn probability {proba:.1%} ({label})")


if __name__ == "__main__":
    main()
