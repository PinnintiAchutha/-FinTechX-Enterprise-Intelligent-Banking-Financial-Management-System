"""Serializers for Payment Gateway Transactions and Refunds."""
from rest_framework import serializers

from .models import PaymentGatewayTransaction, Refund


class RefundSerializer(serializers.ModelSerializer):
    payment_reference = serializers.CharField(source="payment.payment_reference", read_only=True)

    class Meta:
        model = Refund
        fields = [
            "id",
            "refund_reference",
            "payment",
            "payment_reference",
            "amount",
            "reason",
            "status",
            "processed_at",
            "created_at",
        ]
        read_only_fields = ["id", "refund_reference", "status", "processed_at", "created_at"]


class PaymentGatewayTransactionSerializer(serializers.ModelSerializer):
    account_number = serializers.CharField(source="account.account_number", read_only=True)
    refunds = RefundSerializer(many=True, read_only=True)

    class Meta:
        model = PaymentGatewayTransaction
        fields = [
            "id",
            "payment_reference",
            "customer",
            "account",
            "account_number",
            "merchant_name",
            "merchant_category",
            "amount",
            "refunded_amount",
            "currency",
            "gateway_provider",
            "status",
            "callback_payload",
            "refunds",
            "created_at",
        ]


class CreatePaymentSerializer(serializers.Serializer):
    account_id = serializers.UUIDField()
    merchant_name = serializers.CharField(max_length=120)
    merchant_category = serializers.CharField(max_length=40, default="SHOPPING")
    amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    gateway_provider = serializers.CharField(max_length=40, default="FinTechXPay")
    idempotency_key = serializers.CharField(max_length=80, required=False, allow_blank=True)
