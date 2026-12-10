"""Customer onboarding and KYC verification simulation services."""
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.common.exceptions import ValidationDomainError
from apps.common.utils import generate_reference
from apps.operations.models import NotificationCategory
from apps.operations.services import NotificationService

from .models import Customer, KYCDocument, KYCStatus, RiskTier


class CustomerService:
    """Manages customer profile lifecycle and simulated KYC decisions."""

    @staticmethod
    def ensure_profile_for_user(*, user, branch=None) -> Customer:
        existing = Customer.objects.filter(user=user).first()
        if existing:
            return existing
        return Customer.objects.create(
            user=user,
            customer_number=generate_reference("CUS", 8),
            branch=branch,
        )

    @staticmethod
    @transaction.atomic
    def submit_kyc_document(
        *,
        customer: Customer,
        document_type: str,
        document_number: str,
        issuing_country: str = "United States",
        expiry_date=None,
    ) -> KYCDocument:
        if len(document_number.strip()) < 5:
            raise ValidationDomainError("Document number must be at least 5 characters.")

        # Simulated deterministic verification confidence score based on document structure
        score = Decimal("96.50") if document_number.strip().isalnum() else Decimal("84.00")
        doc = KYCDocument.objects.create(
            customer=customer,
            document_type=document_type,
            document_number=document_number.strip().upper(),
            issuing_country=issuing_country,
            expiry_date=expiry_date,
            verification_status=KYCStatus.UNDER_REVIEW,
            simulated_match_score=score,
        )
        customer.kyc_status = KYCStatus.UNDER_REVIEW
        customer.save(update_fields=["kyc_status", "updated_at"])
        NotificationService.notify(
            user=customer.user,
            title="KYC Document Submitted",
            message=f"Your {document_type} is now under compliance review.",
            category=NotificationCategory.KYC,
        )
        return doc

    @staticmethod
    @transaction.atomic
    def review_kyc_document(
        *,
        document: KYCDocument,
        reviewer,
        decision: str,
        notes: str = "",
        risk_tier: str | None = None,
    ) -> KYCDocument:
        if decision not in {KYCStatus.VERIFIED, KYCStatus.REJECTED}:
            raise ValidationDomainError("KYC decision must be VERIFIED or REJECTED.")
        document.verification_status = decision
        document.reviewed_by = reviewer
        document.reviewed_at = timezone.now()
        document.reviewer_notes = notes
        document.save(
            update_fields=[
                "verification_status",
                "reviewed_by",
                "reviewed_at",
                "reviewer_notes",
                "updated_at",
            ]
        )

        customer = document.customer
        customer.kyc_status = decision
        if risk_tier and risk_tier in RiskTier.values:
            customer.risk_tier = risk_tier
        customer.save(update_fields=["kyc_status", "risk_tier", "updated_at"])

        NotificationService.notify(
            user=customer.user,
            title=f"KYC Verification {decision.title()}",
            message=notes or f"Your KYC status has been updated to {decision}.",
            category=NotificationCategory.KYC,
        )
        return document
