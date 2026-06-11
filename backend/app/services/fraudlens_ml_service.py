import pandas as pd


def build_fraudlens_features(data: dict):

    merchant_map = {
        "grocery": 0,
        "retail": 1,
        "luxury_retail": 2,
        "bank_transfer": 3,
        "international_wire": 4,
        "cryptocurrency": 5,
    }

    amount = float(data.get("amount", 0))

    merchant_type = merchant_map.get(
        str(data.get("merchant_type", "retail")).lower(),
        1
    )

    time_of_day = int(data.get("time_of_day", 12))

    device_age_days = int(
        data.get("device_age_days", 180)
    )

    account_age_days = int(
        data.get("account_age_days", 365)
    )

    credit_score = int(
        data.get("credit_score", 700)
    )

    num_transactions_1h = int(
        data.get("num_transactions_1h", 1)
    )

    distance_from_home_km = float(
        data.get("distance_from_home_km", 0)
    )

    country_risk_score = float(
        data.get("country_risk_score", 0.2)
    )

    is_new_beneficiary = int(
        bool(data.get("is_new_beneficiary", False))
    )

    cooling_minutes_remaining = int(
        data.get("cooling_minutes_remaining", 0)
    )

    cooling_period_active = int(
        cooling_minutes_remaining > 0
    )

    requires_family_approval = int(
        bool(data.get("requires_family_approval", False))
    )

    family_approval_status = int(
        data.get("family_approval_status", False)
    )

    beneficiary_age_days = int(
        data.get("beneficiary_age_days", 365)
    )

    transactions_today = max(
        num_transactions_1h,
        1
    )

    avg_transaction_amount_30d = float(
        data.get(
            "avg_transaction_amount_30d",
            amount * 0.8
        )
    )

    failed_login_count_24h = int(
        data.get(
            "failed_login_count_24h",
            0
        )
    )

    merchant_risk_score = float(
        data.get(
            "merchant_risk_score",
            country_risk_score
        )
    )

    previous_fraud_history = int(
        data.get(
            "previous_fraud_history",
            0
        )
    )

    velocity_score = min(
        num_transactions_1h / 20.0,
        1.0
    )

    amount_deviation_score = min(
        abs(
            amount -
            avg_transaction_amount_30d
        )
        /
        max(avg_transaction_amount_30d, 1),
        5.0
    )

    large_amount_flag = int(
        amount >= 5000
    )

    new_device_flag = int(
        device_age_days < 7
    )

    geo_anomaly_flag = int(
        distance_from_home_km > 500
    )

    is_night_transaction = int(
        time_of_day < 5
        or
        time_of_day >= 23
    )

    row = {
        "amount": amount,
        "merchant_type": merchant_type,
        "time_of_day": time_of_day,
        "device_age_days": device_age_days,
        "account_age_days": account_age_days,
        "credit_score": credit_score,
        "num_transactions_1h": num_transactions_1h,
        "distance_from_home_km": distance_from_home_km,
        "country_risk_score": country_risk_score,
        "is_new_beneficiary": is_new_beneficiary,
        "cooling_period_active": cooling_period_active,
        "cooling_minutes_remaining": cooling_minutes_remaining,
        "requires_family_approval": requires_family_approval,
        "family_approval_status": family_approval_status,
        "beneficiary_age_days": beneficiary_age_days,
        "transactions_today": transactions_today,
        "avg_transaction_amount_30d": avg_transaction_amount_30d,
        "failed_login_count_24h": failed_login_count_24h,
        "merchant_risk_score": merchant_risk_score,
        "previous_fraud_history": previous_fraud_history,
        "velocity_score": velocity_score,
        "amount_deviation_score": amount_deviation_score,
        "large_amount_flag": large_amount_flag,
        "new_device_flag": new_device_flag,
        "geo_anomaly_flag": geo_anomaly_flag,
        "is_night_transaction": is_night_transaction
    }

    return pd.DataFrame([row])


def get_ml_probability(model_container, data):

    features = build_fraudlens_features(data)

    model = model_container["model"]

    probability = model.predict_proba(
        features
    )[0][1]

    return float(probability)


def calculate_hybrid_score(
    behavior_score,
    ml_score
):

    final_score = (
        (0.30 * behavior_score)
        +
        (0.70 * ml_score)
    )

    return round(final_score, 4)