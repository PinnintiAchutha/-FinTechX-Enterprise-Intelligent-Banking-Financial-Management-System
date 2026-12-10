"""Tests for ML what-if credit score simulator (PR 062)."""
from apps.ml_engine.credit_simulator import simulate_credit_score_scenarios


def test_what_if_credit_score_simulator():
    res = simulate_credit_score_scenarios(
        annual_income=75000.0,
        debt_to_income=0.55,
        credit_utilization=0.85,
        late_payments_12m=1,
        account_age_months=24,
        avg_balance=2000.0,
        kyc_verified=False,
    )
    assert res["optimized_scenario"]["predicted_credit_score"] >= res["baseline"]["predicted_credit_score"]
    assert res["projected_score_gain"] >= 0
