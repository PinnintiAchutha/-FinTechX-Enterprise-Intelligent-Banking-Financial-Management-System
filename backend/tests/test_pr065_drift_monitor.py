"""Tests for ML artifact integrity and drift monitor (PR 065)."""
from apps.ml_engine.drift_monitor import inspect_model_artifacts_health


def test_inspect_model_artifacts_health():
    health = inspect_model_artifacts_health()
    assert health["all_models_present"] is True
    assert "fraud_classifier_accuracy" in health["metrics"]
