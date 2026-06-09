# Banking Fraud Detection Model Card

## 1. Model Overview

**Model Name:** Banking Fraud Detection Model

**Algorithm:** XGBoost Classifier

**Dataset:** PaySim

**Objective:** Detect fraudulent banking transactions while minimizing missed fraud cases (False Negatives).

---

## 2. Dataset Information

* Total Records: 6,362,620
* Training Records: 5,090,096
* Test Records: 1,272,524
* Fraud Cases: 8,213
* Non-Fraud Cases: 6,354,407

The dataset is highly imbalanced, with legitimate transactions significantly outnumbering fraudulent transactions.

---

## 3. Features Used

### Original Features

* step
* amount
* oldbalanceOrg
* newbalanceOrig
* oldbalanceDest
* newbalanceDest
* transaction type

### Engineered Features

* balance_difference
* transaction_amount_ratio
* large_transaction_flag
* destination_balance_change
* zero_balance_after_txn

### Encoded Features

* type_CASH_OUT
* type_DEBIT
* type_PAYMENT
* type_TRANSFER

Total Features Used: 15

---

## 4. Model Development Process

The following algorithms were evaluated:

1. Logistic Regression
2. Random Forest
3. XGBoost

XGBoost was selected as the final model due to its superior fraud detection performance and ability to maintain extremely low false negatives.

---

## 5. Final Model Performance

### Test Set Results

* ROC-AUC Score: 0.999353
* False Positives: 308
* False Negatives: 5
* Fraud Precision: 84.17%
* Fraud Recall: 99.70%

### Confusion Matrix

| Actual / Predicted | Non-Fraud | Fraud |
| ------------------ | --------- | ----- |
| Non-Fraud          | 1,270,573 | 308   |
| Fraud              | 5         | 1,638 |

---

## 6. Explainability

SHAP (SHapley Additive exPlanations) was used to explain model predictions and identify the most influential features contributing to fraud detection.

Artifacts generated:

* banking_shap.pkl
* banking_feature_columns.json

---

## 7. Model Selection Rationale

Multiple configurations were tested. The final XGBoost model was selected because it achieved the lowest number of false negatives while maintaining excellent overall performance.

In fraud detection systems, minimizing false negatives is critical because undetected fraud can result in direct financial loss.

---

## 8. Deliverables

Generated Artifacts:

* banking_model.pkl
* banking_shap.pkl
* banking_metrics.json
* banking_feature_columns.json
* banking_model_card.md
* banking_predictions.csv

---

## 9. Limitations

* The model is trained on simulated banking transaction data (PaySim).
* Real-world banking behavior may differ from the simulated environment.
* Periodic retraining is recommended when deployed on new transaction streams.

---

## 10. Conclusion

The final Banking Fraud Detection Model successfully detects fraudulent transactions with a ROC-AUC of 0.999353 and a fraud recall of 99.70%, making it highly effective for identifying suspicious banking activities while minimizing missed fraud cases.
