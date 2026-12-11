"""Clean the Telco churn data and create a stratified train/test split.

Issues handled:
- TotalCharges is stored as text and is blank for 11 customers with
  tenure = 0 (they have not been billed yet). It is coerced to numeric
  and those rows are dropped — 7,043 -> 7,032 rows.
- customerID is an identifier, not a feature, so it is dropped.
- Churn is mapped to 1 (Yes) / 0 (No).
- Categorical columns are one-hot encoded (drop_first=True to avoid
  collinearity for the logistic model).
- The split is stratified on Churn (80/20, random_state=42) so the
  churn rate is the same in train and test.
"""
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "Telco-Customer-Churn.csv"


def load_clean() -> pd.DataFrame:
    df = pd.read_csv(RAW)
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    df = df.dropna(subset=["TotalCharges"]).copy()
    df["Churn"] = (df["Churn"] == "Yes").astype(int)
    return df


def main() -> None:
    df = load_clean()
    print(f"Cleaned rows: {len(df):,} (churn rate {df['Churn'].mean():.3f})")
    df.to_csv(ROOT / "data" / "cleaned.csv", index=False)

    X = pd.get_dummies(df.drop(columns=["customerID", "Churn"]), drop_first=True)
    y = df["Churn"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    X_train.to_csv(ROOT / "data" / "X_train.csv", index=False)
    X_test.to_csv(ROOT / "data" / "X_test.csv", index=False)
    y_train.to_csv(ROOT / "data" / "y_train.csv", index=False)
    y_test.to_csv(ROOT / "data" / "y_test.csv", index=False)
    print(f"Train: {len(X_train):,}  Test: {len(X_test):,}  Features: {X.shape[1]}")


if __name__ == "__main__":
    main()
