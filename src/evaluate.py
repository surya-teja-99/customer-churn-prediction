"""Evaluate trained models on the held-out test set and make charts.

Writes results/metrics.json and results/metrics.md, plus charts in
images/: ROC curve, confusion matrix (best model), feature importance
(Random Forest) and churn rate by contract.
"""
import json
import pickle
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix, f1_score, precision_score,
                             recall_score, roc_auc_score, roc_curve)

ROOT = Path(__file__).resolve().parent.parent
sns.set_theme(style="whitegrid")


def load_test():
    X_test = pd.read_csv(ROOT / "data" / "X_test.csv")
    y_test = pd.read_csv(ROOT / "data" / "y_test.csv").squeeze("columns")
    return X_test, y_test


def metrics_for(y_true, y_pred, y_proba):
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred)), 4),
        "recall": round(float(recall_score(y_true, y_pred)), 4),
        "f1": round(float(f1_score(y_true, y_pred)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, y_proba)), 4),
        "confusion_matrix": confusion_matrix(y_true, y_pred).tolist(),
    }


def main() -> None:
    X_test, y_test = load_test()
    (ROOT / "images").mkdir(exist_ok=True)
    (ROOT / "results").mkdir(exist_ok=True)
    results, probas = {}, {}

    for path in sorted((ROOT / "models").glob("*.pkl")):
        name = path.stem
        with open(path, "rb") as f:
            model = pickle.load(f)
        y_pred = model.predict(X_test)
        y_proba = model.predict_proba(X_test)[:, 1]
        probas[name] = y_proba
        results[name] = metrics_for(y_test, y_pred, y_proba)
        print(f"\n{name}\n{classification_report(y_test, y_pred, digits=4)}")

    best = max(results, key=lambda k: results[k]["roc_auc"])
    results["best_model"] = best

    with open(ROOT / "results" / "metrics.json", "w") as f:
        json.dump(results, f, indent=2)

    lines = ["# Test-set metrics (20% held-out, stratified)\n"]
    for name, m in results.items():
        if name == "best_model":
            continue
        lines.append(f"## {name}\n- Accuracy: {m['accuracy']} | Precision: {m['precision']} | "
                     f"Recall: {m['recall']} | F1: {m['f1']} | ROC-AUC: {m['roc_auc']}\n"
                     f"- Confusion matrix [[TN, FP], [FN, TP]]: {m['confusion_matrix']}\n")
    lines.append(f"\nBest model by ROC-AUC: **{best}**\n")
    (ROOT / "results" / "metrics.md").write_text("\n".join(lines))

    # ROC curves
    plt.figure(figsize=(7, 5))
    for name, p in probas.items():
        fpr, tpr, _ = roc_curve(y_test, p)
        plt.plot(fpr, tpr, label=f"{name} (AUC={results[name]['roc_auc']:.3f})")
    plt.plot([0, 1], [0, 1], "k--", alpha=0.5)
    plt.xlabel("False Positive Rate"); plt.ylabel("True Positive Rate")
    plt.title("ROC Curve — Telco Customer Churn"); plt.legend(); plt.tight_layout()
    plt.savefig(ROOT / "images" / "roc_curve.png", dpi=150); plt.close()

    # Confusion matrix for the best model
    with open(ROOT / "models" / f"{best}.pkl", "rb") as f:
        best_model = pickle.load(f)
    cm = confusion_matrix(y_test, best_model.predict(X_test))
    plt.figure(figsize=(5, 4))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
                xticklabels=["No churn", "Churn"], yticklabels=["No churn", "Churn"])
    plt.title(f"Confusion Matrix — {best}"); plt.ylabel("Actual"); plt.xlabel("Predicted")
    plt.tight_layout(); plt.savefig(ROOT / "images" / "confusion_matrix.png", dpi=150); plt.close()

    # Feature importance (Random Forest, if present)
    rf_path = ROOT / "models" / "random_forest.pkl"
    if rf_path.exists():
        with open(rf_path, "rb") as f:
            rf = pickle.load(f)
        imp = (pd.Series(rf.feature_importances_, index=X_test.columns)
               .sort_values(ascending=False).head(12))
        plt.figure(figsize=(8, 5))
        imp.sort_values().plot(kind="barh")
        plt.title("Top 12 Features — Random Forest"); plt.xlabel("Importance")
        plt.tight_layout(); plt.savefig(ROOT / "images" / "feature_importance.png", dpi=150); plt.close()

    # Churn rate by contract + tenure distribution, from the cleaned data
    df = pd.read_csv(ROOT / "data" / "cleaned.csv")
    plt.figure(figsize=(7, 4))
    df.groupby("Contract")["Churn"].mean().sort_values().plot(kind="bar")
    plt.ylabel("Churn rate"); plt.title("Churn Rate by Contract Type")
    plt.tight_layout(); plt.savefig(ROOT / "images" / "churn_by_contract.png", dpi=150); plt.close()

    plt.figure(figsize=(8, 4))
    sns.histplot(data=df, x="tenure", hue="Churn", bins=30, multiple="stack")
    plt.title("Tenure Distribution by Churn"); plt.tight_layout()
    plt.savefig(ROOT / "images" / "tenure_distribution.png", dpi=150); plt.close()
    print(f"\nBest model: {best}")


if __name__ == "__main__":
    main()
