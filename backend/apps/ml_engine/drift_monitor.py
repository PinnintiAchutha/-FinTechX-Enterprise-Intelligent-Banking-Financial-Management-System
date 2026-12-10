"""ML artifact integrity and dataset health inspection utility."""
from pathlib import Path

from django.conf import settings

from apps.ml_engine.services import get_model_metrics

EXPECTED_MODEL_FILES = [
    "fraud_classifier.joblib",
    "anomaly_detector.joblib",
    "credit_score_regressor.joblib",
    "credit_risk_classifier.joblib",
    "loan_eligibility_classifier.joblib",
    "customer_segmenter.joblib",
]


def inspect_model_artifacts_health(models_dir: Path | None = None) -> dict:
    """Verify all trained Joblib artifacts and metrics exist on disk."""
    target = Path(models_dir or settings.ML_MODELS_DIR)
    metrics = get_model_metrics()
    statuses = {name: (target / name).exists() for name in EXPECTED_MODEL_FILES}
    return {
        "all_models_present": all(statuses.values()),
        "artifacts": statuses,
        "metrics": metrics,
    }
