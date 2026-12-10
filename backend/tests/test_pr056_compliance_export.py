"""Tests for fraud alert and compliance CSV exporters (PR 056)."""
from datetime import timedelta
from decimal import Decimal

import pytest
from apps.risk_fraud.exporters import export_compliance_report_csv, export_fraud_alerts_csv
from apps.risk_fraud.services import RiskFraudService
from django.utils import timezone


@pytest.mark.django_db
def test_export_fraud_and_compliance_csv(funded_account, second_customer_account):
    RiskFraudService.evaluate_transfer(
        source_account=funded_account,
        destination_account=second_customer_account,
        amount=Decimal("15000.00"),
    )
    alerts_csv = export_fraud_alerts_csv()
    assert "Alert Ref,Customer,Amount" in alerts_csv
    assert "15000.00" in alerts_csv

    today = timezone.now().date()
    report = RiskFraudService.generate_compliance_report(
        period_start=today - timedelta(days=7), period_end=today
    )
    comp_csv = export_compliance_report_csv(report)
    assert report.report_number in comp_csv
