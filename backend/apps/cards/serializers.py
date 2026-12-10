"""Serializers for Debit & Credit Cards."""
from rest_framework import serializers

from .models import Card, CardNetwork, CardType


class CardSerializer(serializers.ModelSerializer):
    account_number = serializers.CharField(source="account.account_number", read_only=True)

    class Meta:
        model = Card
        fields = [
            "id",
            "customer",
            "account",
            "account_number",
            "card_token",
            "card_last4",
            "card_number_masked",
            "card_type",
            "network",
            "cardholder_name",
            "expiry_month",
            "expiry_year",
            "status",
            "daily_limit",
            "credit_limit",
            "outstanding_credit_balance",
            "online_payments_enabled",
            "international_enabled",
            "atm_enabled",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "customer",
            "card_token",
            "card_last4",
            "card_number_masked",
            "cardholder_name",
            "expiry_month",
            "expiry_year",
            "status",
            "outstanding_credit_balance",
            "created_at",
        ]


class IssueCardSerializer(serializers.Serializer):
    account_id = serializers.UUIDField()
    card_type = serializers.ChoiceField(choices=CardType.choices, default=CardType.DEBIT)
    network = serializers.ChoiceField(choices=CardNetwork.choices, default=CardNetwork.VISA)
    pin = serializers.CharField(min_length=4, max_length=4, default="1234")
    daily_limit = serializers.DecimalField(max_digits=14, decimal_places=2, default="5000.00")
    credit_limit = serializers.DecimalField(max_digits=14, decimal_places=2, default="10000.00")


class CardChargeSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    merchant_name = serializers.CharField(max_length=120)
    category = serializers.CharField(max_length=40, default="SHOPPING")
    is_online = serializers.BooleanField(default=True)
    is_international = serializers.BooleanField(default=False)
