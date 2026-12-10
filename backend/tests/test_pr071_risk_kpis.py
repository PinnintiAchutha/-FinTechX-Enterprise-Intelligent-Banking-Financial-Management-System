"""Tests for fraud precision and false-positive KPI calculator (PR 071)."""
from decimal import Decimal

import pytest
from apps.accounts_auth.models import UserRole
from apps.analytics.risk_kpis import compute_fraud_alert_precision_kpis
from apps.risk_fraud.models import AlertStatus, FraudAlert
from apps.risk_fraud.services import RiskFraudService


@pytest.mark.django_db
def test_fraud_alert_precision_kpis(funded_account, role_clients):
    _, analyst = role_clients[UserRole.RISK_ANALYST]
    a1 = FraudAlert.objects.create(
        alert_reference="FRD-K1",
        customer=funded_account.customer,
        amount=Decimal("5000.00"),
        risk_score=Decimal("0.8500"),
    )
    a2 = FraudAlert.objects.create(
        alert_reference="FRD-K2",
        customer=funded_account.customer,
        amount=Decimal("6000.00"),
        risk_score=Decimal("0.7000"),
    )
    RiskFraudService.resolve_fraud_alert(alert=a1, analyst=analyst, status=AlertStatus.CONFIRMED_FRAUD)
    RiskFraudService.resolve_fraud_alert(alert=a2, analyst=analyst, status=AlertStatus.FALSE_POSITIVE)

    kpis = compute_fraud_alert_precision_kpis()
    assert kpis["confirmed_fraud"] == 1
    assert kpis["false_positives"] == 1
    assert kpis["precision_percent"] == 50.0
    assert kpis["false_positive_rate_percent"] == 50.0
