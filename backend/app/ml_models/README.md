# ML Model Drop Zone (ML Team)

Place trained model artifacts here. The platform loads them automatically at startup.

| File | Domain | Routed when `domain` is |
|------|--------|-------------------------|
| `banking_model.pkl` | Banking | `banking` |
| `account_model.pkl` | Account fraud | `account` |
| `insurance_model.pkl` | Insurance | `insurance` |
| `ecommerce_model.pkl` | E-Commerce | `ecommerce` |

## Expected model interface

Each pickle should be a scikit-learn–compatible estimator supporting:

- `predict(features)` → class label (0/1)
- `predict_proba(features)` → fraud probability

Optional (recommended for explainability):

- `feature_importances_` attribute, **or**
- a callable `explain(features) -> list[dict]` with keys `feature`, `impact`, `direction`

## Feature vector order (default)

`[amount, amount_vs_avg, new_device, ip_mismatch, velocity_count, merchant_risk]`

Coordinate with the backend lead if your training pipeline uses a different order — update `FEATURE_ORDER` in `backend/app/services/model_integration_service.py`.

## Training is out of scope for platform lead

The ML team owns training, evaluation, and delivering `.pkl` files. This folder is integration-only.
