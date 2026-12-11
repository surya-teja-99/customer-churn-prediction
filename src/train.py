"""Train churn models with 5-fold cross-validation and save them.

Models: Logistic Regression (scaled, class_weight='balanced') and
Random Forest (class_weight='balanced_subsample'). XGBoost is tried
only if it is installed; it is not a hard dependency.
"""
import json
import pickle
from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent.parent


def load_split():
    X_train = pd.read_csv(ROOT / "data" / "X_train.csv")
    y_train = pd.read_csv(ROOT / "data" / "y_train.csv").squeeze("columns")
    return X_train, y_train


def main() -> None:
    X_train, y_train = load_split()
    models = {
        "logistic_regression": make_pipeline(
            StandardScaler(),
            LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42),
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=300, class_weight="balanced_subsample",
            random_state=42, n_jobs=-1,
        ),
    }
    try:
        from xgboost import XGBClassifier  # optional
        models["xgboost"] = XGBClassifier(
            n_estimators=300, max_depth=4, learning_rate=0.05,
            subsample=0.9, colsample_bytree=0.9, eval_metric="logloss",
            random_state=42, n_jobs=-1,
        )
    except ImportError:
        print("XGBoost not installed — skipping it.")

    (ROOT / "models").mkdir(exist_ok=True)
    cv_scores = {}
    for name, model in models.items():
        scores = cross_val_score(model, X_train, y_train, cv=5, scoring="roc_auc")
        cv_scores[name] = {"cv_roc_auc_mean": round(float(scores.mean()), 4),
                           "cv_roc_auc_std": round(float(scores.std()), 4)}
        model.fit(X_train, y_train)
        with open(ROOT / "models" / f"{name}.pkl", "wb") as f:
            pickle.dump(model, f)
        print(f"{name}: CV ROC-AUC {scores.mean():.4f} +/- {scores.std():.4f}")

    with open(ROOT / "results" / "cv_scores.json", "w") as f:
        json.dump(cv_scores, f, indent=2)


if __name__ == "__main__":
    main()
