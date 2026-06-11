# FraudLens Model Card v3

## Overview
| Field | Value |
|---|---|
| Model | XGBoost |
| Task | Binary fraud classification |
| Trained | 2026-06-11 04:17 UTC |
| Dataset | 20,000 rows · 5% fraud · probabilistic labels · realistic overlap |
| Split | 70 % train / 15 % val / 15 % test (stratified) |
| Features | 26 |

## Validation Set
| ROC-AUC | PR-AUC | Recall | Precision | F1 |
|---|---|---|---|---|
| 0.8184 | 0.2720 | 0.6667 | 0.1812 | 0.2849 |

## Test Set (held-out)
| ROC-AUC | PR-AUC | Recall | Precision | F1 |
|---|---|---|---|---|
| 0.8418 | 0.2873 | 0.6933 | 0.2118 | 0.3245 |

## Global SHAP Feature Importance
| Rank | Feature | Mean |SHAP| |
|---|---|---|
| 1 | `amount_deviation_score` | 0.6097 |
| 2 | `amount` | 0.2194 |
| 3 | `is_new_beneficiary` | 0.1675 |
| 4 | `num_transactions_1h` | 0.1216 |
| 5 | `avg_transaction_amount_30d` | 0.1010 |
| 6 | `time_of_day` | 0.0765 |
| 7 | `failed_login_count_24h` | 0.0626 |
| 8 | `country_risk_score` | 0.0371 |
| 9 | `merchant_risk_score` | 0.0365 |
| 10 | `requires_family_approval` | 0.0267 |

## Dataset Design
Labels are assigned **probabilistically** via a logistic function of weighted risk
factors plus Gaussian noise (σ=1.5).  This guarantees genuine overlap:
- Some fraud rows have low predicted risk (hard negatives for the model)
- Some legit rows score high (false alarm candidates)
- No single feature perfectly separates the classes

## Leakage Policy
All engineered features are ratio/threshold signals derived from raw transaction
attributes only.  The latent risk score used for label generation is discarded
and **not** included as a feature.

## Integration Output (per transaction)
```json
{
  "fraud_probability": 0.73,
  "risk_score": 73,
  "top_risk_factors": [
    {"feature": "country_risk_score", "shap_value": 0.42},
    {"feature": "num_transactions_1h", "shap_value": 0.38},
    {"feature": "is_new_beneficiary", "shap_value": 0.27}
  ]
}
```

## Limitations
Synthetic training data with realistic but imperfect distributions.
Retrain on confirmed analyst decisions for production deployment.
