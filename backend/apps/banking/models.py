"""BankAccount, FixedDepositDetail, RecurringDepositDetail, and AccountStatement models."""
from decimal import Decimal

from django.db import models

from apps.common.models import UUIDTimeStampedModel
from apps.common.money import to_decimal
from apps.customers.models import Customer
from apps.organization.models import Branch


class AccountType(models.TextChoices):
    SAVINGS = "SAVINGS", "Savings Account"
    CURRENT = "CURRENT", "Current Account"
    FIXED_DEPOSIT = "FIXED_DEPOSIT", "Fixed Deposit"
    RECURRING_DEPOSIT = "RECURRING_DEPOSIT", "Recurring Deposit"


class AccountStatus(models.TextChoices):
    ACTIVE = "ACTIVE", "Active"
    FROZEN = "FROZEN", "Frozen"
    CLOSED = "CLOSED", "Closed"


class BankAccount(UUIDTimeStampedModel):
    """Normalized simulated customer bank account supporting multiple product types."""

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="accounts")
    branch = models.ForeignKey(
        Branch, null=True, blank=True, on_delete=models.SET_NULL, related_name="accounts"
    )
    account_number = models.CharField(max_length=24, unique=True, db_index=True)
    account_type = models.CharField(
        max_length=24, choices=AccountType.choices, default=AccountType.SAVINGS, db_index=True
    )
    nickname = models.CharField(max_length=80, blank=True, default="")
    currency = models.CharField(max_length=8, default="USD")
    balance = models.DecimalField(max_digits=16, decimal_places=2, default=Decimal("0.00"))
    overdraft_limit = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("3.50"))
    daily_transfer_limit = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("25000.00"))
    status = models.CharField(
        max_length=16, choices=AccountStatus.choices, default=AccountStatus.ACTIVE, db_index=True
    )
    frozen_reason = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["customer", "account_type", "status"]),
        ]

    @property
    def available_balance(self):
        return to_decimal(self.balance) + to_decimal(self.overdraft_limit)

    def __str__(self) -> str:
        return f"{self.account_number} ({self.account_type})"


class FixedDepositDetail(UUIDTimeStampedModel):
    """Term-deposit metadata attached to a FIXED_DEPOSIT BankAccount."""

    account = models.OneToOneField(
        BankAccount, on_delete=models.CASCADE, related_name="fixed_deposit_detail"
    )
    source_account = models.ForeignKey(
        BankAccount,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="funded_fixed_deposits",
    )
    principal_amount = models.DecimalField(max_digits=16, decimal_places=2)
    tenure_months = models.PositiveIntegerField()
    annual_interest_rate = models.DecimalField(max_digits=5, decimal_places=2)
    maturity_date = models.DateField()
    maturity_amount = models.DecimalField(max_digits=16, decimal_places=2)
    auto_renew = models.BooleanField(default=False)
    is_matured = models.BooleanField(default=False)


class RecurringDepositDetail(UUIDTimeStampedModel):
    """Installment-based deposit metadata attached to a RECURRING_DEPOSIT BankAccount."""

    account = models.OneToOneField(
        BankAccount, on_delete=models.CASCADE, related_name="recurring_deposit_detail"
    )
    source_account = models.ForeignKey(
        BankAccount,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="funded_recurring_deposits",
    )
    monthly_installment = models.DecimalField(max_digits=14, decimal_places=2)
    tenure_months = models.PositiveIntegerField()
    installments_paid = models.PositiveIntegerField(default=1)
    annual_interest_rate = models.DecimalField(max_digits=5, decimal_places=2)
    next_due_date = models.DateField()
    maturity_amount = models.DecimalField(max_digits=16, decimal_places=2)


class AccountStatement(UUIDTimeStampedModel):
    """Generated periodic account statement snapshot."""

    account = models.ForeignKey(BankAccount, on_delete=models.CASCADE, related_name="statements")
    statement_number = models.CharField(max_length=32, unique=True, db_index=True)
    period_start = models.DateField()
    period_end = models.DateField()
    opening_balance = models.DecimalField(max_digits=16, decimal_places=2)
    closing_balance = models.DecimalField(max_digits=16, decimal_places=2)
    total_credits = models.DecimalField(max_digits=16, decimal_places=2)
    total_debits = models.DecimalField(max_digits=16, decimal_places=2)
    transaction_count = models.PositiveIntegerField(default=0)
    summary_payload = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-created_at"]
