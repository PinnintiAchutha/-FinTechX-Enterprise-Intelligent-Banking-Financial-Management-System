"""Local ML inference services auto-loading or training Joblib artifacts."""
from functools import lru_cache
import json
from pathlib import Path

from django.conf import settings
import joblib
import pandas as pd

from .train_models import SEGMENT_LABELS, train_and_save_all_models


def _ensure_model_file(filename: str) -> Path:
    models_dir = Path(settings.ML_MODELS_DIR)
    target = models_dir / filename
    if not target.exists():
        train_and_save_all_models(models_dir)
    return target


@lru_cache(maxsize=16)
def load_model(filename: str):
    return joblib.load(_ensure_model_file(filename))


def get_model_metrics() -> dict:
    metrics_path = Path(settings.ML_MODELS_DIR) / "model_metrics.json"
    if not metrics_path.exists():
        return train_and_save_all_models()
    with metrics_path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


class FraudMLService:
    """Predicts transaction fraud probability and unusual behavior anomaly scores."""

    CHANNEL_MAP = {"WEB": 0, "MOBILE": 1, "API": 2, "SCHEDULED": 2}

    @classmethod
    def predict(
        cls,
        *,
        amount: float,
        hour_of_day: int,
        tx_velocity_24h: int,
        amount_to_balance_ratio: float,
        is_new_beneficiary: bool,
        channel: str = "WEB",
    ) -> dict:
        row = pd.DataFrame(
            [
                {
                    "amount": float(amount),
                    "hour_of_day": int(hour_of_day),
                    "tx_velocity_24h": int(tx_velocity_24h),
                    "amount_to_balance_ratio": float(amount_to_balance_ratio),
                    "is_new_beneficiary": int(is_new_beneficiary),
                    "channel_code": cls.CHANNEL_MAP.get(channel, 0),
                }
            ]
        )
        clf = load_model("fraud_classifier.joblib")
        det = load_model("anomaly_detector.joblib")
        fraud_prob = float(clf.predict_proba(row)[0][1])
        is_anomaly = int(det.predict(row)[0]) == -1
        anomaly_raw = float(-det.decision_function(row)[0])
        return {
            "fraud_probability": round(fraud_prob, 4),
            "is_unusual_anomaly": is_anomaly,
            "anomaly_score": round(max(0.0, anomaly_raw), 4),
        }


class CreditRiskService:
    """Predicts customer credit score (300-850) and probability of default."""

    @staticmethod
    def predict(
        *,
        annual_income: float,
        debt_to_income: float,
        credit_utilization: float,
        late_payments_12m: int,
        account_age_months: int,
        avg_balance: float,
        kyc_verified: bool,
    ) -> dict:
        row = pd.DataFrame(
            [
                {
                    "annual_income": float(annual_income),
                    "debt_to_income": float(debt_to_income),
                    "credit_utilization": float(credit_utilization),
                    "late_payments_12m": int(late_payments_12m),
                    "account_age_months": int(account_age_months),
                    "avg_balance": float(avg_balance),
                    "kyc_verified": int(kyc_verified),
                }
            ]
        )
        reg = load_model("credit_score_regressor.joblib")
        clf = load_model("credit_risk_classifier.joblib")
        score = int(max(300, min(850, round(float(reg.predict(row)[0])))))
        default_prob = float(clf.predict_proba(row)[0][1])
        band = (
            "EXCELLENT"
            if score >= 750
            else ("GOOD" if score >= 680 else ("FAIR" if score >= 600 else "POOR"))
        )
        return {
            "predicted_credit_score": score,
            "default_probability": round(default_prob, 4),
            "credit_band": band,
        }


class LoanEligibilityService:
    """Predicts loan approval probability from financial ratios and KYC state."""

    @staticmethod
    def predict_eligibility(
        *,
        annual_income: float,
        requested_amount: float,
        tenure_months: int,
        existing_monthly_debt: float,
        proposed_emi: float,
        kyc_verified: bool,
    ) -> dict:
        monthly_income = max(1.0, annual_income / 12.0)
        dti_ratio = min(1.5, (existing_monthly_debt + proposed_emi) / monthly_income)
        row = pd.DataFrame(
            [
                {
                    "annual_income": float(annual_income),
                    "requested_amount": float(requested_amount),
                    "tenure_months": int(tenure_months),
                    "existing_monthly_debt": float(existing_monthly_debt),
                    "proposed_emi": float(proposed_emi),
                    "dti_ratio": float(dti_ratio),
                    "kyc_verified": int(kyc_verified),
                }
            ]
        )
        clf = load_model("loan_eligibility_classifier.joblib")
        prob = float(clf.predict_proba(row)[0][1])
        decision = "APPROVE" if prob >= 0.65 else ("REVIEW" if prob >= 0.40 else "DECLINE")
        return {
            "approval_probability": round(prob, 4),
            "dti_ratio": round(dti_ratio, 4),
            "recommended_decision": decision,
        }


class CustomerSegmentationService:
    """Segments customers into behavioral personas using K-Means."""

    @staticmethod
    def segment(
        *,
        monthly_spend: float,
        savings_rate: float,
        tx_frequency: int,
        discretionary_ratio: float,
        digital_channel_share: float,
    ) -> dict:
        row = pd.DataFrame(
            [
                {
                    "monthly_spend": float(monthly_spend),
                    "savings_rate": float(max(0.0, min(0.95, savings_rate))),
                    "tx_frequency": int(tx_frequency),
                    "discretionary_ratio": float(discretionary_ratio),
                    "digital_channel_share": float(digital_channel_share),
                }
            ]
        )
        pipe = load_model("customer_segmenter.joblib")
        cluster_id = int(pipe.predict(row)[0])
        return {
            "cluster_id": cluster_id,
            "segment_label": SEGMENT_LABELS.get(cluster_id, "Core Retail"),
        }


class PersonalizedBudgetRecommender:
    """Generates personalized budgeting & savings recommendations from spend history."""

    @staticmethod
    def recommend(*, monthly_income: float, category_spend: dict[str, float]) -> dict:
        total_spend = sum(category_spend.values())
        savings_rate = max(0.0, (monthly_income - total_spend) / max(1.0, monthly_income))
        recommendations = []

        if savings_rate < 0.20:
            recommendations.append(
                {
                    "priority": "HIGH",
                    "category": "SAVINGS",
                    "advice": (
                        f"Your current savings rate is {savings_rate * 100:.1f}%. "
                        "Aim for at least 20% via an automated monthly Recurring Deposit."
                    ),
                }
            )
        for cat, amt in sorted(category_spend.items(), key=lambda x: x[1], reverse=True):
            share = amt / max(1.0, monthly_income)
            if cat in {"DINING", "SHOPPING", "ENTERTAINMENT"} and share > 0.15:
                target = round(amt * 0.80, 2)
                recommendations.append(
                    {
                        "priority": "MEDIUM",
                        "category": cat,
                        "advice": (
                            f"{cat} accounts for {share * 100:.1f}% of income (${amt:.2f}). "
                            f"Suggested monthly budget cap: ${target:.2f}."
                        ),
                    }
                )
        if not recommendations:
            recommendations.append(
                {
                    "priority": "LOW",
                    "category": "OVERALL",
                    "advice": "Your spending distribution is healthy; consider locking surplus funds in a Fixed Deposit.",
                }
            )
        return {
            "monthly_income": round(monthly_income, 2),
            "total_spend": round(total_spend, 2),
            "savings_rate_percent": round(savings_rate * 100, 2),
            "recommendations": recommendations,
        }
