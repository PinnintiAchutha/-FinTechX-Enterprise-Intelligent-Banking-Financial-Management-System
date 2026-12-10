"""Models for Budget Management and Expense Tracking."""
from django.db import models

from apps.banking.models import BankAccount
from apps.common.models import UUIDTimeStampedModel
from apps.customers.models import Customer


class ExpenseCategory(models.TextChoices):
    HOUSING = "HOUSING", "Housing & Rent"
    GROCERIES = "GROCERIES", "Groceries"
    DINING = "DINING", "Dining & Cafes"
    UTILITIES = "UTILITIES", "Utilities & Bills"
    TRANSPORT = "TRANSPORT", "Transport & Fuel"
    SHOPPING = "SHOPPING", "Shopping & Retail"
    HEALTHCARE = "HEALTHCARE", "Healthcare"
    ENTERTAINMENT = "ENTERTAINMENT", "Entertainment"
    TRAVEL = "TRAVEL", "Travel"
    OTHER = "OTHER", "Other"


class Budget(UUIDTimeStampedModel):
    """Monthly spending budget per category for a customer."""

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="budgets")
    category = models.CharField(max_length=24, choices=ExpenseCategory.choices)
    month = models.PositiveSmallIntegerField()
    year = models.PositiveSmallIntegerField()
    limit_amount = models.DecimalField(max_digits=14, decimal_places=2)
    alert_threshold_percent = models.PositiveSmallIntegerField(default=80)

    class Meta:
        ordering = ["-year", "-month", "category"]
        unique_together = ("customer", "category", "month", "year")

    def __str__(self) -> str:
        return f"{self.customer.customer_number} {self.category} ({self.month}/{self.year})"


class Expense(UUIDTimeStampedModel):
    """Recorded customer expense linked to budget utilization."""

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="expenses")
    account = models.ForeignKey(
        BankAccount, null=True, blank=True, on_delete=models.SET_NULL, related_name="expenses"
    )
    category = models.CharField(
        max_length=24, choices=ExpenseCategory.choices, default=ExpenseCategory.OTHER, db_index=True
    )
    merchant = models.CharField(max_length=120)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    expense_date = models.DateField(db_index=True)
    description = models.CharField(max_length=255, blank=True, default="")
    transaction_reference = models.CharField(max_length=40, blank=True, default="")

    class Meta:
        ordering = ["-expense_date", "-created_at"]
