"""Views for Transfers, Beneficiaries, Transaction History, and Scheduled Transfers."""
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts_auth.models import UserRole
from apps.banking.models import BankAccount
from apps.common.exceptions import ValidationDomainError
from apps.customers.services import CustomerService
from apps.operations.services import AuditService

from .models import Beneficiary, ScheduledTransfer, ScheduledTransferStatus, Transaction
from .serializers import (
    BeneficiarySerializer,
    ExecuteTransferSerializer,
    ScheduledTransferSerializer,
    TransactionSerializer,
)
from .services import BeneficiaryService, ScheduledTransferService, TransferService


class BeneficiaryViewSet(viewsets.ModelViewSet):
    serializer_class = BeneficiarySerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["nickname", "account_number", "bank_name"]

    def get_queryset(self):
        return Beneficiary.objects.filter(customer__user=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        customer = CustomerService.ensure_profile_for_user(user=request.user)
        beneficiary = BeneficiaryService.add_beneficiary(
            customer=customer,
            nickname=serializer.validated_data["nickname"],
            account_number=serializer.validated_data["account_number"],
            bank_name=serializer.validated_data.get("bank_name", "FinTechX Core Bank"),
            ifsc=serializer.validated_data.get("ifsc_or_routing", "FXUS0001"),
        )
        return Response(BeneficiarySerializer(beneficiary).data, status=status.HTTP_201_CREATED)


class TransactionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["transaction_type", "status", "is_flagged", "account"]
    search_fields = ["reference", "description", "account__account_number"]
    ordering_fields = ["created_at", "amount", "risk_score"]

    def get_queryset(self):
        user = self.request.user
        qs = Transaction.objects.select_related("account", "counterparty_account", "account__customer")
        if user.role in {
            UserRole.EMPLOYEE,
            UserRole.BRANCH_MANAGER,
            UserRole.RISK_ANALYST,
            UserRole.ADMIN,
        }:
            return qs.all()
        return qs.filter(account__customer__user=user)


class ExecuteTransferView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ExecuteTransferSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        account_qs = BankAccount.objects.filter(pk=data["source_account_id"])
        if request.user.role == UserRole.CUSTOMER:
            account_qs = account_qs.filter(customer__user=request.user)
        source_account = account_qs.first()
        if not source_account:
            raise ValidationDomainError("Source account not found or not accessible.")

        idem_key = data.get("idempotency_key") or request.META.get("HTTP_IDEMPOTENCY_KEY") or None
        result = TransferService.execute_transfer(
            source_account=source_account,
            destination_account_number=data["destination_account_number"],
            amount=data["amount"],
            description=data["description"],
            actor=request.user,
            idempotency_key=idem_key,
            channel=data["channel"],
        )
        AuditService.log(
            actor=request.user,
            action="TRANSFER_EXECUTED",
            resource_type="Transaction",
            resource_id=result["transfer_reference"],
            request=request,
            metadata={"amount": result["amount"], "dest": result["destination_account_number"]},
        )
        return Response(result, status=status.HTTP_201_CREATED)


class ScheduledTransferViewSet(viewsets.ModelViewSet):
    serializer_class = ScheduledTransferSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["status", "frequency"]

    def get_queryset(self):
        user = self.request.user
        qs = ScheduledTransfer.objects.select_related("source_account", "source_account__customer")
        if user.role in {UserRole.EMPLOYEE, UserRole.BRANCH_MANAGER, UserRole.ADMIN}:
            return qs.all()
        return qs.filter(source_account__customer__user=user)

    def perform_create(self, serializer):
        source = serializer.validated_data["source_account"]
        if self.request.user.role == UserRole.CUSTOMER and source.customer.user_id != self.request.user.id:
            raise ValidationDomainError("You can only schedule transfers from your own accounts.")
        serializer.save()

    @action(detail=True, methods=["post"], url_path="toggle-pause")
    def toggle_pause(self, request, pk=None):
        st = self.get_object()
        st.status = (
            ScheduledTransferStatus.PAUSED
            if st.status == ScheduledTransferStatus.ACTIVE
            else ScheduledTransferStatus.ACTIVE
        )
        st.save(update_fields=["status", "updated_at"])
        return Response(ScheduledTransferSerializer(st).data)

    @action(detail=False, methods=["post"], url_path="process-due")
    def process_due(self, request):
        count = ScheduledTransferService.run_due_transfers()
        return Response({"processed_count": count})
