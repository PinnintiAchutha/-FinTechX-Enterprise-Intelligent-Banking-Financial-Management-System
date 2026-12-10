"""Tests for z-score unusual transaction explainer (PR 064)."""
from apps.ml_engine.anomaly_explainer import explain_transaction_deviation


def test_explain_transaction_deviation():
    history = [50.0, 55.0, 48.0, 52.0, 49.0, 51.0]
    normal = explain_transaction_deviation(amount=53.0, historical_amounts=history)
    assert normal["is_outlier"] is False

    spike = explain_transaction_deviation(amount=1500.0, historical_amounts=history)
    assert spike["is_outlier"] is True
    assert spike["z_score"] > 2.5
