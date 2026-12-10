"""Normalized models for double-entry accounting ledger and financial reconciliation."""
from django.conf import settings
from django.db import models

from apps.common.models import UUIDTimeStampedModel


class LedgerAccountCategory(models.TextChoices):
    ASSET = "ASSET", "Asset"
    LIABILITY = "LIABILITY", "Liability"
    EQUITY = "EQUITY", "Equity"
    REVENUE = "REVENUE", "Revenue"
    EXPENSE = "EXPENSE", "Expense"


class LedgerAccount(UUIDTimeStampedModel):
    """General Ledger account in the bank's Chart of Accounts."""

    code = models.CharField(max_length=32, unique=True, db_index=True)
    name = models.CharField(max_length=120)
    category = models.CharField(max_length=20, choices=LedgerAccountCategory.choices)
    balance = models.DecimalField(max_digits=18, decimal_places=2, default="0.00")
    is_system = models.BooleanField(default=True)

    class Meta:
        ordering = ["code"]

    def __str__(self) -> str:
        return f"{self.code} - {self.name} ({self.category})"


class LedgerJournal(UUIDTimeStampedModel):
    """Balanced accounting journal grouping debit and credit legs."""

    journal_reference = models.CharField(max_length=40, unique=True, db_index=True)
    event_type = models.CharField(max_length=50, db_index=True)
    description = models.CharField(max_length=255)
    total_amount = models.DecimalField(max_digits=18, decimal_places=2)
    related_reference = models.CharField(max_length=64, blank=True, default="", db_index=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="ledger_journals",
    )

    class Meta:
        ordering = ["-created_at"]


class EntrySide(models.TextChoices):
    DEBIT = "DEBIT", "Debit"
    CREDIT = "CREDIT", "Credit"


class LedgerEntry(UUIDTimeStampedModel):
    """Immutable debit or credit line item belonging to a LedgerJournal."""

    journal = models.ForeignKey(LedgerJournal, on_delete=models.CASCADE, related_name="entries")
    ledger_account = models.ForeignKey(
        LedgerAccount, on_delete=models.PROTECT, related_name="entries"
    )
    side = models.CharField(max_length=10, choices=EntrySide.choices)
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    memo = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        ordering = ["created_at"]
        indexes = [
            models.Index(fields=["ledger_account", "side"]),
        ]


class ReconciliationStatus(models.TextChoices):
    MATCHED = "MATCHED", "Matched"
    DISCREPANCY = "DISCREPANCY", "Discrepancy Detected"


class ReconciliationRecord(UUIDTimeStampedModel):
    """Stores results of automated trial-balance and sub-ledger reconciliation runs."""

    run_reference = models.CharField(max_length=40, unique=True, db_index=True)
    reconciliation_date = models.DateField(db_index=True)
    total_debits = models.DecimalField(max_digits=18, decimal_places=2)
    total_credits = models.DecimalField(max_digits=18, decimal_places=2)
    customer_subledger_total = models.DecimalField(max_digits=18, decimal_places=2)
    gl_deposits_total = models.DecimalField(max_digits=18, decimal_places=2)
    variance_amount = models.DecimalField(max_digits=18, decimal_places=2, default="0.00")
    status = models.CharField(max_length=20, choices=ReconciliationStatus.choices)
    notes = models.TextField(blank=True, default="")
    triggered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="reconciliation_runs",
    )

    class Meta:
        ordering = ["-created_at"]
