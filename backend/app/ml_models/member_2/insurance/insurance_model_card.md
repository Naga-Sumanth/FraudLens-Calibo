
# Insurance Fraud Detection Model Card

## Model Information

Model Name: Insurance Fraud Detector
Algorithm: Random Forest Classifier

## Dataset

Records: 3000

Target Variable:
fraud_reported

Classes:
0 = Legitimate Claim
1 = Fraudulent Claim

## Features

Total Features Used: 250

Key Engineered Features:

- claim_risk_ratio
- claim_to_premium_ratio
- claim_severity_score
- collision_risk_score
- witness_risk
- state_risk_score
- occupation_risk_score
- vehicle_risk_score
- policy_age_days
- new_policy_flag

## Performance

Accuracy: 73.5%

Precision: 43.75%

Recall: 39.16%

F1 Score: 41.33%

ROC AUC: 64.72%

## Top SHAP Features

- claim_severity_score
- collision_type_Front Collision
- incident_type_Single Vehicle Collision
- incident_type_Vehicle Theft
- total_claim_amount
- vehicle_claim
- property_claim
- claim_risk_ratio

## Intended Use

Fraud risk assessment for insurance claims.

## Limitations

Dataset size is relatively small.
Model may miss some fraud cases.
Human analyst review is recommended.
