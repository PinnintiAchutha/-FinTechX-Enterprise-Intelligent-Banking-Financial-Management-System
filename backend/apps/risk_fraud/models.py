"""Models for Fraud Alerts, Credit Scores, Risk Assessments, and Compliance Reports."""
from django.conf import settings
from django.db import models

from apps.banking.models import BankAccount
from apps.common.models import UUIDTimeStampedModel
from apps.customers.models import Customer


class AlertSeverity(models.TextChoices):
    LOW = "LOW", "Low"
    MEDIUM = "MEDIUM", "Medium"
    HIGH = "HIGH", "High"
    CRITICAL = "CRITICAL", "Critical"


class AlertStatus(models.TextChoices):
    OPEN = "OPEN", "Open"
    UNDER_INVESTIGATION = "UNDER_INVESTIGATION", "Under Investigation"
    FALSE_POSITIVE = "FALSE_POSITIVE", "False Positive"
    CONFIRMED_FRAUD = "CONFIRMED_FRAUD", "Confirmed Fraud"


class FraudAlert(UUIDTimeStampedModel):
    """Real-time fraud or unusual transaction alert raised by rules + ML."""

    alert_reference = models.CharField(max_length=32, unique=True, db_index=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="fraud_alerts")
    account = models.ForeignKey(
        BankAccount, null=True, blank=True, on_delete=models.SET_NULL, related_name="fraud_alerts"
    )
    transaction_reference = models.CharField(max_length=40, blank=True, default="")
    amount = models.DecimalField(max_digits=16, decimal_places=2, default="0.00")
    risk_score = models.DecimalField(max_digits=5, decimal_places=4)
    severity = models.CharField(
        max_length=16, choices=AlertSeverity.choices, default=AlertSeverity.MEDIUM, db_index=True
    )
    status = models.CharField(
        max_length=24, choices=AlertStatus.choices, default=AlertStatus.OPEN, db_index=True
    )
    reasons = models.JSONField(default=list)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="reviewed_fraud_alerts",
    )
    resolution_notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["customer", "status"]),
        ]


class CreditScoreRecord(UUIDTimeStampedModel):
    """Persisted ML-predicted credit score and risk band for a customer."""

    customer = models.ForeignKey(
        Customer, on_delete=models.CASCADE, related_name="credit_score_records"
    )
    score = models.PositiveIntegerField()
    credit_band = models.CharField(max_length=20)
    default_probability = models.DecimalField(max_digits=5, decimal_places=4)
    factors = models.JSONField(default=dict)

    class Meta:
        ordering = ["-created_at"]


class RiskAssessment(UUIDTimeStampedModel):
    """Holistic customer risk & behavioral assessment snapshot."""

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="risk_assessments")
    assessed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="performed_risk_assessments",
    )
    overall_risk_score = models.DecimalField(max_digits=5, decimal_places=2)
    risk_tier = models.CharField(max_length=16)
    segment_label = models.CharField(max_length=40)
    findings = models.JSONField(default=dict)
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-created_at"]


class ComplianceReport(UUIDTimeStampedModel):
    """Simulated AML / CTR / STR regulatory compliance report."""

    report_number = models.CharField(max_length=32, unique=True, db_index=True)
    report_type = models.CharField(max_length=24, default="AML_SUMMARY")
    period_start = models.DateField()
    period_end = models.DateField()
    high_value_tx_count = models.PositiveIntegerField(default=0)
    flagged_tx_count = models.PositiveIntegerField(default=0)
    open_fraud_alerts = models.PositiveIntegerField(default=0)
    pending_kyc_count = models.PositiveIntegerField(default=0)
    summary_payload = models.JSONField(default=dict)
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="compliance_reports",
    )

    class Meta:
        ordering = ["-created_at"]
