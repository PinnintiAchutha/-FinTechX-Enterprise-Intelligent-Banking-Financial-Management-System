"""Serializers for Fraud Alerts, Credit Scores, Risk Assessments, and Compliance."""
from rest_framework import serializers

from .models import ComplianceReport, CreditScoreRecord, FraudAlert, RiskAssessment


class FraudAlertSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source="customer.user.full_name", read_only=True)
    account_number = serializers.CharField(source="account.account_number", read_only=True)

    class Meta:
        model = FraudAlert
        fields = [
            "id",
            "alert_reference",
            "customer",
            "customer_name",
            "account",
            "account_number",
            "transaction_reference",
            "amount",
            "risk_score",
            "severity",
            "status",
            "reasons",
            "resolution_notes",
            "created_at",
        ]


class CreditScoreRecordSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source="customer.user.full_name", read_only=True)

    class Meta:
        model = CreditScoreRecord
        fields = [
            "id",
            "customer",
            "customer_name",
            "score",
            "credit_band",
            "default_probability",
            "factors",
            "created_at",
        ]


class RiskAssessmentSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source="customer.user.full_name", read_only=True)

    class Meta:
        model = RiskAssessment
        fields = [
            "id",
            "customer",
            "customer_name",
            "overall_risk_score",
            "risk_tier",
            "segment_label",
            "findings",
            "notes",
            "created_at",
        ]


class ComplianceReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = ComplianceReport
        fields = [
            "id",
            "report_number",
            "report_type",
            "period_start",
            "period_end",
            "high_value_tx_count",
            "flagged_tx_count",
            "open_fraud_alerts",
            "pending_kyc_count",
            "summary_payload",
            "created_at",
        ]
