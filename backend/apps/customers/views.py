"""Views for Customer profiles and KYC verification workflows."""
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts_auth.models import UserRole
from apps.accounts_auth.permissions import IsEmployeeOrAbove
from apps.operations.services import AuditService

from .models import Customer, KYCDocument
from .serializers import CustomerSerializer, KYCDocumentSerializer
from .services import CustomerService


class CustomerViewSet(viewsets.ModelViewSet):
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["kyc_status", "risk_tier", "branch"]
    search_fields = ["customer_number", "user__email", "user__first_name", "user__last_name"]

    def get_queryset(self):
        user = self.request.user
        qs = Customer.objects.select_related("user", "branch").prefetch_related("kyc_documents")
        if user.role in {
            UserRole.EMPLOYEE,
            UserRole.BRANCH_MANAGER,
            UserRole.RISK_ANALYST,
            UserRole.ADMIN,
        }:
            return qs.all()
        return qs.filter(user=user)

    @action(detail=False, methods=["get", "patch"], url_path="me")
    def my_profile(self, request):
        customer = CustomerService.ensure_profile_for_user(user=request.user)
        if request.method == "PATCH":
            serializer = CustomerSerializer(customer, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)
        return Response(CustomerSerializer(customer).data)


class KYCDocumentViewSet(viewsets.ModelViewSet):
    serializer_class = KYCDocumentSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["verification_status", "document_type"]

    def get_queryset(self):
        user = self.request.user
        qs = KYCDocument.objects.select_related("customer", "customer__user", "reviewed_by")
        if user.role in {
            UserRole.EMPLOYEE,
            UserRole.BRANCH_MANAGER,
            UserRole.RISK_ANALYST,
            UserRole.ADMIN,
        }:
            return qs.all()
        return qs.filter(customer__user=user)

    def create(self, request, *args, **kwargs):
        customer = CustomerService.ensure_profile_for_user(user=request.user)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        doc = CustomerService.submit_kyc_document(
            customer=customer,
            document_type=serializer.validated_data["document_type"],
            document_number=serializer.validated_data["document_number"],
            issuing_country=serializer.validated_data.get("issuing_country", "United States"),
            expiry_date=serializer.validated_data.get("expiry_date"),
        )
        AuditService.log(
            actor=request.user,
            action="KYC_SUBMITTED",
            resource_type="KYCDocument",
            resource_id=str(doc.id),
            request=request,
        )
        return Response(KYCDocumentSerializer(doc).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="review", permission_classes=[IsEmployeeOrAbove])
    def review(self, request, pk=None):
        document = self.get_object()
        decision = request.data.get("decision", "")
        notes = request.data.get("notes", "")
        risk_tier = request.data.get("risk_tier")
        updated = CustomerService.review_kyc_document(
            document=document,
            reviewer=request.user,
            decision=decision,
            notes=notes,
            risk_tier=risk_tier,
        )
        AuditService.log(
            actor=request.user,
            action=f"KYC_{decision}",
            resource_type="KYCDocument",
            resource_id=str(updated.id),
            request=request,
            metadata={"customer_id": str(updated.customer_id)},
        )
        return Response(KYCDocumentSerializer(updated).data)
