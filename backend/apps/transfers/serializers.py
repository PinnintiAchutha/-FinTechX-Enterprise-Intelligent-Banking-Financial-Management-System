"""Serializers for Beneficiaries, Transactions, Transfers, and ScheduledTransfers."""
from rest_framework import serializers

from .models import Beneficiary, ScheduledTransfer, Transaction


class BeneficiarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Beneficiary
        fields = [
            "id",
            "nickname",
            "account_number",
            "bank_name",
            "ifsc_or_routing",
            "is_internal",
            "is_verified",
            "created_at",
        ]
        read_only_fields = ["id", "is_internal", "is_verified", "created_at"]


class TransactionSerializer(serializers.ModelSerializer):
    account_number = serializers.CharField(source="account.account_number", read_only=True)
    counterparty_number = serializers.CharField(
        source="counterparty_account.account_number", read_only=True
    )

    class Meta:
        model = Transaction
        fields = [
            "id",
            "reference",
            "account",
            "account_number",
            "counterparty_account",
            "counterparty_number",
            "transaction_type",
            "amount",
            "balance_after",
            "status",
            "description",
            "risk_score",
            "is_flagged",
            "metadata",
            "created_at",
        ]


class ExecuteTransferSerializer(serializers.Serializer):
    source_account_id = serializers.UUIDField()
    destination_account_number = serializers.CharField(max_length=32)
    amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    description = serializers.CharField(max_length=255, required=False, default="Money Transfer")
    idempotency_key = serializers.CharField(max_length=80, required=False, allow_blank=True)
    channel = serializers.ChoiceField(choices=["WEB", "MOBILE", "API"], default="WEB")


class ScheduledTransferSerializer(serializers.ModelSerializer):
    source_account_number = serializers.CharField(
        source="source_account.account_number", read_only=True
    )

    class Meta:
        model = ScheduledTransfer
        fields = [
            "id",
            "source_account",
            "source_account_number",
            "destination_account_number",
            "amount",
            "frequency",
            "next_run_at",
            "description",
            "status",
            "executions_count",
            "last_error",
            "created_at",
        ]
        read_only_fields = ["id", "status", "executions_count", "last_error", "created_at"]
