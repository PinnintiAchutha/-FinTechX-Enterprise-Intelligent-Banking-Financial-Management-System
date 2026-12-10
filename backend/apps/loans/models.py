"""Models for Loan Products, Loan Applications, Active Loans, and EMI Schedules."""
from django.conf import settings
from django.db import models

from apps.banking.models import BankAccount
from apps.common.models import UUIDTimeStampedModel
from apps.customers.models import Customer


class LoanProduct(UUIDTimeStampedModel):
    """Configurable loan product catalog."""

    code = models.CharField(max_length=24, unique=True)
    name = models.CharField(max_length=120)
    min_amount = models.DecimalField(max_digits=14, decimal_places=2, default="1000.00")
    max_amount = models.DecimalField(max_digits=14, decimal_places=2, default="250000.00")
    min_tenure_months = models.PositiveIntegerField(default=6)
    max_tenure_months = models.PositiveIntegerField(default=84)
    annual_interest_rate = models.DecimalField(max_digits=5, decimal_places=2, default="10.50")
    processing_fee_percent = models.DecimalField(max_digits=4, decimal_places=2, default="1.00")
    description = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["code"]

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


class LoanApplicationStatus(models.TextChoices):
    PENDING = "PENDING", "Pending Review"
    APPROVED = "APPROVED", "Approved"
    REJECTED = "REJECTED", "Rejected"
    DISBURSED = "DISBURSED", "Disbursed"


class LoanApplication(UUIDTimeStampedModel):
    """Customer loan application enriched with ML eligibility assessment."""

    application_number = models.CharField(max_length=32, unique=True, db_index=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="loan_applications")
    product = models.ForeignKey(LoanProduct, on_delete=models.PROTECT, related_name="applications")
    disbursement_account = models.ForeignKey(
        BankAccount, on_delete=models.PROTECT, related_name="loan_applications"
    )
    requested_amount = models.DecimalField(max_digits=14, decimal_places=2)
    tenure_months = models.PositiveIntegerField()
    purpose = models.CharField(max_length=160)
    annual_income_declared = models.DecimalField(max_digits=14, decimal_places=2)
    existing_monthly_debt = models.DecimalField(max_digits=14, decimal_places=2, default="0.00")
    ml_eligibility_score = models.DecimalField(max_digits=5, decimal_places=4, default="0.7500")
    ml_recommended_decision = models.CharField(max_length=24, default="REVIEW")
    status = models.CharField(
        max_length=20,
        choices=LoanApplicationStatus.choices,
        default=LoanApplicationStatus.PENDING,
        db_index=True,
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="reviewed_loan_applications",
    )
    review_notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-created_at"]


class LoanStatus(models.TextChoices):
    ACTIVE = "ACTIVE", "Active"
    PAID_OFF = "PAID_OFF", "Paid Off"
    DEFAULTED = "DEFAULTED", "Defaulted"


class Loan(UUIDTimeStampedModel):
    """Disbursed active loan account with amortization tracking."""

    loan_number = models.CharField(max_length=32, unique=True, db_index=True)
    application = models.OneToOneField(
        LoanApplication, on_delete=models.CASCADE, related_name="loan"
    )
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="loans")
    disbursement_account = models.ForeignKey(
        BankAccount, on_delete=models.PROTECT, related_name="loans"
    )
    principal_amount = models.DecimalField(max_digits=14, decimal_places=2)
    annual_interest_rate = models.DecimalField(max_digits=5, decimal_places=2)
    tenure_months = models.PositiveIntegerField()
    emi_amount = models.DecimalField(max_digits=14, decimal_places=2)
    outstanding_principal = models.DecimalField(max_digits=14, decimal_places=2)
    total_interest_payable = models.DecimalField(max_digits=14, decimal_places=2)
    status = models.CharField(
        max_length=20, choices=LoanStatus.choices, default=LoanStatus.ACTIVE, db_index=True
    )
    disbursed_at = models.DateTimeField()
    next_due_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]


class EMIStatus(models.TextChoices):
    UPCOMING = "UPCOMING", "Upcoming"
    PAID = "PAID", "Paid"
    OVERDUE = "OVERDUE", "Overdue"


class EMISchedule(UUIDTimeStampedModel):
    """Single monthly installment schedule item for a Loan."""

    loan = models.ForeignKey(Loan, on_delete=models.CASCADE, related_name="emi_schedule")
    installment_number = models.PositiveIntegerField()
    due_date = models.DateField(db_index=True)
    principal_component = models.DecimalField(max_digits=14, decimal_places=2)
    interest_component = models.DecimalField(max_digits=14, decimal_places=2)
    total_emi = models.DecimalField(max_digits=14, decimal_places=2)
    penalty_amount = models.DecimalField(max_digits=12, decimal_places=2, default="0.00")
    remaining_balance = models.DecimalField(max_digits=14, decimal_places=2)
    status = models.CharField(
        max_length=16, choices=EMIStatus.choices, default=EMIStatus.UPCOMING, db_index=True
    )
    paid_at = models.DateTimeField(null=True, blank=True)
    transaction_reference = models.CharField(max_length=40, blank=True, default="")

    class Meta:
        ordering = ["installment_number"]
        unique_together = ("loan", "installment_number")
        indexes = [
            models.Index(fields=["status", "due_date"]),
        ]
