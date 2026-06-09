
# Ecommerce Fraud Detection Model Card

## Model Information

Model Name: Ecommerce Fraud Detector

Algorithm: XGBoost

## Dataset

Records: 151112

Target Variable:
class

Classes:
0 = Legitimate Transaction
1 = Fraudulent Transaction

## Features

Total Features Used: 17

Engineered Features:

- account_age_hours
- purchase_velocity
- device_risk
- ip_risk_score
- quick_purchase_flag
- browser_risk_score
- source_risk_score

## Performance

Accuracy: 95.66%

Precision: 98.72%

Recall: 54.31%

F1 Score: 70.07%

ROC AUC: 84.67%

## Top SHAP Features

- device_risk
- account_age_hours
- purchase_velocity
- ip_risk_score
- purchase_value
- account_age
- browser_risk_score
- source_risk_score

## Intended Use

Real-time ecommerce fraud detection.

## Limitations

Recall can still be improved.
Requires feature engineering pipeline before inference.
Human review recommended for high-risk transactions.
