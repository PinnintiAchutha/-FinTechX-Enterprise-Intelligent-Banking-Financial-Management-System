"""Tests for ML model feature importance explainability (PR 061)."""
from apps.ml_engine.explainability import (
    get_fraud_feature_importances,
    get_loan_feature_importances,
)


def test_ml_feature_importances():
    fraud_imp = get_fraud_feature_importances()
    assert len(fraud_imp) == 6
    assert abs(sum(x["importance"] for x in fraud_imp) - 1.0) < 0.01

    loan_imp = get_loan_feature_importances()
    assert len(loan_imp) == 7
    assert loan_imp[0]["importance"] >= loan_imp[-1]["importance"]
