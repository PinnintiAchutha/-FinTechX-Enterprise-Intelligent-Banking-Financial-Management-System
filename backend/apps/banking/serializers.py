"""Serializers for BankAccounts, Fixed/Recurring Deposits, and Statements."""
from rest_framework import serializers

from .models import (
    AccountStatement,
    BankAccount,
    FixedDepositDetail,
    RecurringDepositDetail,
)


class FixedDepositDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = FixedDepositDetail
        fields = [
            "id",
            "source_account",
            "principal_amount",
            "tenure_months",
            "annual_interest_rate",
            "maturity_date",
            "maturity_amount",
            "auto_renew",
            "is_matured",
        ]


class RecurringDepositDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecurringDepositDetail
        fields = [
            "id",
            "source_account",
            "monthly_installment",
            "tenure_months",
            "installments_paid",
            "annual_interest_rate",
            "next_due_date",
            "maturity_amount",
        ]


class BankAccountSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source="customer.user.full_name", read_only=True)
    customer_number = serializers.CharField(source="customer.customer_number", read_only=True)
    branch_name = serializers.CharField(source="branch.name", read_only=True)
    available_balance = serializers.DecimalField(max_digits=16, decimal_places=2, read_only=True)
    fixed_deposit_detail = FixedDepositDetailSerializer(read_only=True)
    recurring_deposit_detail = RecurringDepositDetailSerializer(read_only=True)

    class Meta:
        model = BankAccount
        fields = [
            "id",
            "customer",
            "customer_name",
            "customer_number",
            "branch",
            "branch_name",
            "account_number",
            "account_type",
            "nickname",
            "currency",
            "balance",
            "available_balance",
            "overdraft_limit",
            "interest_rate",
            "daily_transfer_limit",
            "status",
            "frozen_reason",
            "fixed_deposit_detail",
            "recurring_deposit_detail",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "customer",
            "account_number",
            "balance",
            "status",
            "created_at",
        ]


class OpenAccountSerializer(serializers.Serializer):
    account_type = serializers.ChoiceField(choices=["SAVINGS", "CURRENT"])
    initial_deposit = serializers.DecimalField(max_digits=14, decimal_places=2, default="0.00")
    nickname = serializers.CharField(max_length=80, required=False, allow_blank=True, default="")


class CashOperationSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    description = serializers.CharField(max_length=255, required=False, default="Cash operation")
    idempotency_key = serializers.CharField(max_length=64, required=False, allow_blank=True)


class OpenFixedDepositSerializer(serializers.Serializer):
    source_account_id = serializers.UUIDField()
    principal_amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    tenure_months = serializers.IntegerField(min_value=3, max_value=120)
    auto_renew = serializers.BooleanField(default=False)


class OpenRecurringDepositSerializer(serializers.Serializer):
    source_account_id = serializers.UUIDField()
    monthly_installment = serializers.DecimalField(max_digits=14, decimal_places=2)
    tenure_months = serializers.IntegerField(min_value=6, max_value=120)


class AccountStatementSerializer(serializers.ModelSerializer):
    account_number = serializers.CharField(source="account.account_number", read_only=True)

    class Meta:
        model = AccountStatement
        fields = [
            "id",
            "account",
            "account_number",
            "statement_number",
            "period_start",
            "period_end",
            "opening_balance",
            "closing_balance",
            "total_credits",
            "total_debits",
            "transaction_count",
            "summary_payload",
            "created_at",
        ]
