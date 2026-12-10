"""Customer profile and KYC Verification simulation models."""
from django.conf import settings
from django.db import models

from apps.common.models import UUIDTimeStampedModel
from apps.organization.models import Branch


class KYCStatus(models.TextChoices):
    PENDING = "PENDING", "Pending Submission"
    UNDER_REVIEW = "UNDER_REVIEW", "Under Review"
    VERIFIED = "VERIFIED", "Verified"
    REJECTED = "REJECTED", "Rejected"


class RiskTier(models.TextChoices):
    LOW = "LOW", "Low Risk"
    MEDIUM = "MEDIUM", "Medium Risk"
    HIGH = "HIGH", "High Risk"


class Customer(UUIDTimeStampedModel):
    """Retail/Business banking customer profile."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="customer_profile",
    )
    customer_number = models.CharField(max_length=24, unique=True, db_index=True)
    branch = models.ForeignKey(
        Branch,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="customers",
    )
    date_of_birth = models.DateField(null=True, blank=True)
    address = models.TextField(blank=True, default="")
    city = models.CharField(max_length=80, blank=True, default="")
    state = models.CharField(max_length=80, blank=True, default="")
    postal_code = models.CharField(max_length=20, blank=True, default="")
    country = models.CharField(max_length=80, default="United States")
    occupation = models.CharField(max_length=100, blank=True, default="")
    annual_income = models.DecimalField(max_digits=14, decimal_places=2, default="60000.00")
    kyc_status = models.CharField(
        max_length=20,
        choices=KYCStatus.choices,
        default=KYCStatus.PENDING,
        db_index=True,
    )
    risk_tier = models.CharField(
        max_length=16,
        choices=RiskTier.choices,
        default=RiskTier.LOW,
    )
    segment_label = models.CharField(max_length=40, default="Core Retail")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.customer_number} - {self.user.full_name}"


class DocumentType(models.TextChoices):
    PASSPORT = "PASSPORT", "Passport"
    NATIONAL_ID = "NATIONAL_ID", "National ID"
    DRIVERS_LICENSE = "DRIVERS_LICENSE", "Driver's License"
    UTILITY_BILL = "UTILITY_BILL", "Proof of Address"


class KYCDocument(UUIDTimeStampedModel):
    """Simulated KYC identity document submission and verification record."""

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="kyc_documents")
    document_type = models.CharField(max_length=24, choices=DocumentType.choices)
    document_number = models.CharField(max_length=64)
    issuing_country = models.CharField(max_length=80, default="United States")
    expiry_date = models.DateField(null=True, blank=True)
    verification_status = models.CharField(
        max_length=20,
        choices=KYCStatus.choices,
        default=KYCStatus.UNDER_REVIEW,
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="reviewed_kyc_documents",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    reviewer_notes = models.TextField(blank=True, default="")
    simulated_match_score = models.DecimalField(max_digits=5, decimal_places=2, default="95.00")

    class Meta:
        ordering = ["-created_at"]
