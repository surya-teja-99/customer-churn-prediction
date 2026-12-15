# Model card

## Task

Predict whether a telecom customer will churn (`Churn` = 1) from account,
service, contract, and billing features in the IBM Telco Customer Churn
dataset (7,032 cleaned rows, 26.58% churn).

## Models evaluated

Metrics below are from `results/metrics.json`, measured on the held-out
20% test set (1,407 customers).

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
| --- | --- | --- | --- | --- | --- |
| Logistic Regression | 0.7264 | 0.4909 | 0.7968 | 0.6075 | 0.8350 |
| Random Forest | 0.7932 | 0.6426 | 0.5000 | 0.5624 | 0.8201 |

Confusion matrices (rows = actual retained/churned,
columns = predicted retained/churned):

- Logistic Regression: `[[724, 309], [76, 298]]`
- Random Forest: `[[929, 104], [187, 187]]`

## Recommendation

Logistic Regression is the preferred model for retention work despite its
lower accuracy: it catches 79.68% of churners (298 of 374 in the test set)
versus 50% for Random Forest, at the cost of more false alarms
(309 vs 104). Missing a churner is usually more expensive than a
retention offer to a customer who would have stayed.

## Limitations

- Single-company, historical snapshot data; behaviour and pricing change
  over time, so performance on current customers is not guaranteed.
- No usage, support-contact, or service-quality history features.
- Precision is modest (~0.49 for Logistic Regression): about half of
  flagged customers would not have churned, so offers should be cheap or
  targeted further.
- XGBoost was not evaluated in this run.
