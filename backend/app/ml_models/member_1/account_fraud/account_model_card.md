# Account Fraud Detection Module (NeurIPS 2022 Bank Account Fraud Dataset)

## Overview

This module focuses on detecting fraudulent bank account applications using the Bank Account Fraud Dataset Suite (NeurIPS 2022). The objective is to identify high-risk accounts during the onboarding process by leveraging machine learning, feature engineering, and explainable AI techniques.

---

## Dataset Information

**Dataset:** Bank Account Fraud Dataset Suite (NeurIPS 2022)

**Target Variable:**

* `fraud_bool`

  * 0 = Genuine
  * 1 = Fraudulent

### Dataset Statistics

* Total Records: 1,000,000
* Genuine Records: 988,971
* Fraud Records: 11,029
* Fraud Percentage: 1.10%
* Genuine Percentage: 98.90%

The dataset is highly imbalanced, making fraud detection a challenging classification problem.

---

## Selected Features

The following mandatory features were used for model development:

* income
* customer_age
* name_email_similarity
* email_is_free
* phone_home_valid
* phone_mobile_valid
* device_os
* current_address_months_count

---

## Feature Engineering

Three business-oriented risk features were created to improve fraud detection performance.

### Identity Risk Score

Measures identity consistency using email similarity and email provider information.

Components:

* name_email_similarity
* email_is_free

### Device Risk Score

Measures device-related risk based on contact verification signals.

Components:

* phone_home_valid
* phone_mobile_valid

### Contact Validity Score

Measures reliability of customer contact information.

Components:

* phone_home_valid
* phone_mobile_valid
* email_is_free

---

## Data Preprocessing

The following preprocessing steps were performed:

1. Feature selection based on project requirements.
2. Creation of engineered risk features.
3. One-hot encoding of categorical variables.
4. Train-test split using stratified sampling.
5. Class imbalance handling using class weighting.
6. Feature validation and schema verification.

Final feature matrix size:

* 14 features

Training data:

* 800,000 records

Testing data:

* 200,000 records

---

## Models Evaluated

Three machine learning algorithms were trained and compared.

### Random Forest

Performance:

* ROC-AUC: 0.7997
* Recall: 0.3087
* F1 Score: 0.1074

### XGBoost

Performance:

* ROC-AUC: 0.7903
* Recall: 0.5662
* F1 Score: 0.0755

### LightGBM

Performance:

* ROC-AUC: 0.8028
* Recall: 0.6029
* F1 Score: 0.0742

---

## Final Model Training

The selected LightGBM model was retrained using the complete training dataset.

### Final Model Performance

* ROC-AUC: 0.8315
* Recall: 0.7407
* F1 Score: 0.0662

### Model Selection Rationale

LightGBM was selected as the final model because it achieved:

* Highest ROC-AUC score
* Highest fraud detection recall
* Best overall fraud identification capability

In fraud detection systems, recall is prioritized because missing fraudulent applications can result in significant financial losses.

---

## Explainable AI (SHAP Analysis)

SHAP (SHapley Additive exPlanations) was used to interpret model predictions and identify the most influential fraud indicators.

### Top Contributing Features

| Rank | Feature                      |
| ---- | ---------------------------- |
| 1    | current_address_months_count |
| 2    | device_os_windows            |
| 3    | income                       |
| 4    | customer_age                 |
| 5    | phone_home_valid             |
| 6    | contact_validity_score       |
| 7    | name_email_similarity        |
| 8    | identity_risk_score          |
| 9    | device_os_macintosh          |
| 10   | device_risk_score            |

### Key Insight

The model primarily relies on:

* Address stability
* Device characteristics
* Customer income
* Contact verification
* Identity consistency

The engineered features were among the top predictors, validating the effectiveness of the feature engineering process.

---

## Deliverables Generated

### Model Artifacts

account_model.pkl

### Explainability

account_shap.pkl

### Metrics

account_metrics.json

### Feature Schema

account_feature_columns.json

### Documentation

account_model_card.md

### Predictions

account_predictions.csv

---

## Output Format

The model supports the following inference structure:

{
"risk_score": 91,
"prediction": "Fraud",
"top_features": [
"current_address_months_count",
"income",
"identity_risk_score"
]
}

---

## Conclusion

A production-ready account fraud detection pipeline was successfully developed using LightGBM and SHAP explainability. The final system achieves strong fraud detection capability while maintaining model transparency through feature importance and explainable AI techniques. The solution is suitable for integration into larger fraud monitoring and risk assessment platforms.
