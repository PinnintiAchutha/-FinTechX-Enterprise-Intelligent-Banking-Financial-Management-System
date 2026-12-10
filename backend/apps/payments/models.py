"""Models for Payment Gateway simulation and Refund Management."""
from django.conf import settings
from django.db import models

from apps.banking.models import BankAccount
from apps.common.models import UUIDTimeStampedModel
from apps.customers.models import Customer


class PaymentStatus(models.TextChoices):
    INITIATED = "INITIATED", "Initiated"
    CAPTURED = "CAPTURED", "Captured"
    FAILED = "FAILED", "Failed"
    PARTIALLY_REFUNDED = "PARTIALLY_REFUNDED", "Partially Refunded"
    REFUNDED = "REFUNDED", "Refunded"


class PaymentGatewayTransaction(UUIDTimeStampedModel):
    """Simulated merchant payment gateway transaction."""

    payment_reference = models.CharField(max_length=40, unique=True, db_index=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="payments")
    account = models.ForeignKey(BankAccount, on_delete=models.CASCADE, related_name="payments")
    merchant_name = models.CharField(max_length=120)
    merchant_category = models.CharField(max_length=40, default="SHOPPING")
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    refunded_amount = models.DecimalField(max_digits=14, decimal_places=2, default="0.00")
    currency = models.CharField(max_length=8, default="USD")
    gateway_provider = models.CharField(max_length=40, default="FinTechXPay")
    status = models.CharField(
        max_length=24, choices=PaymentStatus.choices, default=PaymentStatus.CAPTURED, db_index=True
    )
    idempotency_key = models.CharField(max_length=80, null=True, blank=True, unique=True)
    callback_payload = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-created_at"]


class RefundStatus(models.TextChoices):
    PENDING = "PENDING", "Pending"
    PROCESSED = "PROCESSED", "Processed"
    REJECTED = "REJECTED", "Rejected"


class Refund(UUIDTimeStampedModel):
    """Customer or merchant refund linked to a captured PaymentGatewayTransaction."""

    refund_reference = models.CharField(max_length=40, unique=True, db_index=True)
    payment = models.ForeignKey(
        PaymentGatewayTransaction, on_delete=models.CASCADE, related_name="refunds"
    )
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    reason = models.CharField(max_length=255)
    status = models.CharField(
        max_length=20, choices=RefundStatus.choices, default=RefundStatus.PROCESSED
    )
    processed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="processed_refunds",
    )
    processed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
