"""Fraud alert precision, false-positive rate, and resolution breakdown KPIs."""
from apps.risk_fraud.models import AlertStatus, FraudAlert


def compute_fraud_alert_precision_kpis() -> dict:
    """Calculate confirmed fraud rate vs false-positive rate among resolved alerts."""
    confirmed = FraudAlert.objects.filter(status=AlertStatus.CONFIRMED_FRAUD).count()
    false_pos = FraudAlert.objects.filter(status=AlertStatus.FALSE_POSITIVE).count()
    resolved = confirmed + false_pos
    open_count = FraudAlert.objects.filter(status=AlertStatus.OPEN).count()
    return {
        "open_alerts": open_count,
        "confirmed_fraud": confirmed,
        "false_positives": false_pos,
        "precision_percent": round((confirmed / resolved) * 100.0, 2) if resolved else 0.0,
        "false_positive_rate_percent": round((false_pos / resolved) * 100.0, 2) if resolved else 0.0,
    }
