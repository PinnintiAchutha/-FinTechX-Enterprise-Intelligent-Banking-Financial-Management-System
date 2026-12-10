"""Serializers for Customer profiles and KYC documents."""
from rest_framework import serializers

from apps.common.utils import mask_identifier

from .models import Customer, KYCDocument


class KYCDocumentSerializer(serializers.ModelSerializer):
    masked_document_number = serializers.SerializerMethodField()

    class Meta:
        model = KYCDocument
        fields = [
            "id",
            "customer",
            "document_type",
            "document_number",
            "masked_document_number",
            "issuing_country",
            "expiry_date",
            "verification_status",
            "reviewed_by",
            "reviewed_at",
            "reviewer_notes",
            "simulated_match_score",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "customer",
            "verification_status",
            "reviewed_by",
            "reviewed_at",
            "reviewer_notes",
            "simulated_match_score",
            "created_at",
        ]

    def get_masked_document_number(self, obj: KYCDocument) -> str:
        return mask_identifier(obj.document_number, 4)


class CustomerSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source="user.email", read_only=True)
    full_name = serializers.CharField(source="user.full_name", read_only=True)
    branch_name = serializers.CharField(source="branch.name", read_only=True)
    kyc_documents = KYCDocumentSerializer(many=True, read_only=True)

    class Meta:
        model = Customer
        fields = [
            "id",
            "user",
            "email",
            "full_name",
            "customer_number",
            "branch",
            "branch_name",
            "date_of_birth",
            "address",
            "city",
            "state",
            "postal_code",
            "country",
            "occupation",
            "annual_income",
            "kyc_status",
            "risk_tier",
            "segment_label",
            "kyc_documents",
            "created_at",
        ]
        read_only_fields = ["id", "user", "customer_number", "kyc_status", "risk_tier", "segment_label", "created_at"]
