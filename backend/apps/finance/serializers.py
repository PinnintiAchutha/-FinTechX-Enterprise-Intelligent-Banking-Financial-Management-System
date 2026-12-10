"""Serializers for Budgets and Expenses."""
from rest_framework import serializers

from .models import Budget, Expense


class BudgetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Budget
        fields = [
            "id",
            "category",
            "month",
            "year",
            "limit_amount",
            "alert_threshold_percent",
            "created_at",
        ]


class ExpenseSerializer(serializers.ModelSerializer):
    account_number = serializers.CharField(source="account.account_number", read_only=True)
    expense_date = serializers.DateField(required=False)

    class Meta:
        model = Expense
        fields = [
            "id",
            "account",
            "account_number",
            "category",
            "merchant",
            "amount",
            "expense_date",
            "description",
            "transaction_reference",
            "created_at",
        ]
