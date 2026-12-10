"""Models for Beneficiaries, Transactions, IdempotencyRecords, and ScheduledTransfers."""
from django.conf import settings
from django.db import models

from apps.banking.models import BankAccount
from apps.common.models import UUIDTimeStampedModel
from apps.customers.models import Customer


class Beneficiary(UUIDTimeStampedModel):
    """Saved transfer recipient managed by a customer."""

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="beneficiaries")
    nickname = models.CharField(max_length=80)
    account_number = models.CharField(max_length=32, db_index=True)
    bank_name = models.CharField(max_length=120, default="FinTechX Core Bank")
    ifsc_or_routing = models.CharField(max_length=24, default="FXUS0001")
    is_internal = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=True)

    class Meta:
        ordering = ["-created_at"]
        unique_together = ("customer", "account_number")

    def __str__(self) -> str:
        return f"{self.nickname} ({self.account_number})"


class TransactionType(models.TextChoices):
    DEPOSIT = "DEPOSIT", "Deposit"
    WITHDRAWAL = "WITHDRAWAL", "Withdrawal"
    TRANSFER_IN = "TRANSFER_IN", "Transfer In"
    TRANSFER_OUT = "TRANSFER_OUT", "Transfer Out"
    LOAN_DISBURSEMENT = "LOAN_DISBURSEMENT", "Loan Disbursement"
    EMI_PAYMENT = "EMI_PAYMENT", "EMI Payment"
    CARD_CHARGE = "CARD_CHARGE", "Card Charge"
    PAYMENT_GATEWAY = "PAYMENT_GATEWAY", "Payment Gateway"
    REFUND = "REFUND", "Refund"
    INTEREST = "INTEREST", "Interest Credit"


class TransactionStatus(models.TextChoices):
    PENDING = "PENDING", "Pending"
    COMPLETED = "COMPLETED", "Completed"
    FAILED = "FAILED", "Failed"
    BLOCKED_FRAUD = "BLOCKED_FRAUD", "Blocked by Fraud Engine"


class Transaction(UUIDTimeStampedModel):
    """Immutable financial transaction ledger entry per account."""

    reference = models.CharField(max_length=40, unique=True, db_index=True)
    account = models.ForeignKey(BankAccount, on_delete=models.CASCADE, related_name="transactions")
    counterparty_account = models.ForeignKey(
        BankAccount,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="counterparty_transactions",
    )
    transaction_type = models.CharField(
        max_length=24, choices=TransactionType.choices, db_index=True
    )
    amount = models.DecimalField(max_digits=16, decimal_places=2)
    balance_after = models.DecimalField(max_digits=16, decimal_places=2)
    status = models.CharField(
        max_length=20, choices=TransactionStatus.choices, default=TransactionStatus.COMPLETED
    )
    description = models.CharField(max_length=255, blank=True, default="")
    idempotency_key = models.CharField(
        max_length=80, null=True, blank=True, unique=True, db_index=True
    )
    risk_score = models.DecimalField(max_digits=5, decimal_places=4, default="0.0000")
    is_flagged = models.BooleanField(default=False, db_index=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["account", "created_at"]),
            models.Index(fields=["transaction_type", "status"]),
            models.Index(fields=["account", "transaction_type", "created_at"]),
        ]

    def __str__(self) -> str:
        return f"{self.reference} | {self.transaction_type} | {self.amount}"


class IdempotencyRecord(UUIDTimeStampedModel):
    """Prevents duplicate financial mutations across retries and double clicks."""

    key = models.CharField(max_length=80, unique=True, db_index=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    endpoint = models.CharField(max_length=120)
    request_hash = models.CharField(max_length=64)
    response_status = models.PositiveIntegerField(default=200)
    response_body = models.JSONField(default=dict)


class TransferFrequency(models.TextChoices):
    ONCE = "ONCE", "One-Time"
    WEEKLY = "WEEKLY", "Weekly"
    MONTHLY = "MONTHLY", "Monthly"


class ScheduledTransferStatus(models.TextChoices):
    ACTIVE = "ACTIVE", "Active"
    PAUSED = "PAUSED", "Paused"
    COMPLETED = "COMPLETED", "Completed"
    FAILED = "FAILED", "Failed"


class ScheduledTransfer(UUIDTimeStampedModel):
    """Recurring or future-dated simulated transfer executed via Celery."""

    source_account = models.ForeignKey(
        BankAccount, on_delete=models.CASCADE, related_name="scheduled_outgoing"
    )
    destination_account_number = models.CharField(max_length=32)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    frequency = models.CharField(
        max_length=16, choices=TransferFrequency.choices, default=TransferFrequency.MONTHLY
    )
    next_run_at = models.DateTimeField(db_index=True)
    description = models.CharField(max_length=255, blank=True, default="Scheduled transfer")
    status = models.CharField(
        max_length=16,
        choices=ScheduledTransferStatus.choices,
        default=ScheduledTransferStatus.ACTIVE,
        db_index=True,
    )
    executions_count = models.PositiveIntegerField(default=0)
    last_error = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["next_run_at"]
