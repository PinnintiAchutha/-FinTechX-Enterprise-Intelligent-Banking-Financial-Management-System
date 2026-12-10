"""Feature importance explainability extractor for local Scikit-learn tree models."""
from apps.ml_engine.services import load_model

FRAUD_FEATURES = [
    "amount",
    "hour_of_day",
    "tx_velocity_24h",
    "amount_to_balance_ratio",
    "is_new_beneficiary",
    "channel_code",
]

LOAN_FEATURES = [
    "annual_income",
    "requested_amount",
    "tenure_months",
    "existing_monthly_debt",
    "proposed_emi",
    "dti_ratio",
    "kyc_verified",
]


def _extract_ranked(model_filename: str, feature_names: list[str]) -> list[dict]:
    model = load_model(model_filename)
    importances = getattr(model, "feature_importances_", [])
    pairs = [
        {"feature": name, "importance": round(float(val), 4)}
        for name, val in zip(feature_names, importances, strict=False)
    ]
    return sorted(pairs, key=lambda x: x["importance"], reverse=True)


def get_fraud_feature_importances() -> list[dict]:
    return _extract_ranked("fraud_classifier.joblib", FRAUD_FEATURES)


def get_loan_feature_importances() -> list[dict]:
    return _extract_ranked("loan_eligibility_classifier.joblib", LOAN_FEATURES)
