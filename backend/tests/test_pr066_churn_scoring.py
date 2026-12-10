"""Tests for customer engagement and churn risk scoring (PR 066)."""
from apps.ml_engine.churn_scoring import score_customer_engagement


def test_score_customer_engagement():
    engaged = score_customer_engagement(
        days_since_last_tx=3, monthly_tx_count=18, active_products_count=3
    )
    assert engaged["churn_risk_tier"] == "LOW"

    dormant = score_customer_engagement(
        days_since_last_tx=90, monthly_tx_count=0, active_products_count=1
    )
    assert dormant["churn_risk_tier"] == "HIGH"
    assert dormant["churn_risk_score"] == 100
