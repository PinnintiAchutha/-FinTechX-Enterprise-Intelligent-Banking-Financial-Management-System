"""Models for simulated Debit and Credit Cards."""
from django.db import models

from apps.banking.models import BankAccount
from apps.common.models import UUIDTimeStampedModel
from apps.customers.models import Customer


class CardType(models.TextChoices):
    DEBIT = "DEBIT", "Debit Card"
    CREDIT = "CREDIT", "Credit Card"


class CardNetwork(models.TextChoices):
    VISA = "VISA", "Visa"
    MASTERCARD = "MASTERCARD", "Mastercard"


class CardStatus(models.TextChoices):
    ACTIVE = "ACTIVE", "Active"
    FROZEN = "FROZEN", "Frozen"
    BLOCKED = "BLOCKED", "Blocked"


class Card(UUIDTimeStampedModel):
    """Simulated Debit or Credit card linked to a BankAccount and Customer."""

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="cards")
    account = models.ForeignKey(BankAccount, on_delete=models.CASCADE, related_name="cards")
    card_token = models.CharField(max_length=40, unique=True, db_index=True)
    card_last4 = models.CharField(max_length=4)
    card_number_masked = models.CharField(max_length=24)
    card_type = models.CharField(max_length=12, choices=CardType.choices, default=CardType.DEBIT)
    network = models.CharField(max_length=16, choices=CardNetwork.choices, default=CardNetwork.VISA)
    cardholder_name = models.CharField(max_length=120)
    expiry_month = models.PositiveSmallIntegerField()
    expiry_year = models.PositiveSmallIntegerField()
    status = models.CharField(max_length=16, choices=CardStatus.choices, default=CardStatus.ACTIVE)
    daily_limit = models.DecimalField(max_digits=14, decimal_places=2, default="5000.00")
    credit_limit = models.DecimalField(max_digits=14, decimal_places=2, default="0.00")
    outstanding_credit_balance = models.DecimalField(
        max_digits=14, decimal_places=2, default="0.00"
    )
    online_payments_enabled = models.BooleanField(default=True)
    international_enabled = models.BooleanField(default=False)
    atm_enabled = models.BooleanField(default=True)
    pin_hash = models.CharField(max_length=128)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.card_type} {self.card_number_masked} ({self.status})"
