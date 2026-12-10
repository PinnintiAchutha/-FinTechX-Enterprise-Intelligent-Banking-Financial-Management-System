"""Views for Payment Gateway Simulation and Refund Management."""
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts_auth.models import UserRole
from apps.banking.models import BankAccount
from apps.customers.services import CustomerService
from apps.operations.services import AuditService

from .models import PaymentGatewayTransaction, Refund
from .serializers import (
    CreatePaymentSerializer,
    PaymentGatewayTransactionSerializer,
    RefundSerializer,
)
from .services import PaymentService


class PaymentGatewayViewSet(viewsets.ModelViewSet):
    serializer_class = PaymentGatewayTransactionSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["status", "merchant_category", "gateway_provider"]
    search_fields = ["payment_reference", "merchant_name"]

    def get_queryset(self):
        user = self.request.user
        qs = PaymentGatewayTransaction.objects.select_related("customer", "account").prefetch_related(
            "refunds"
        )
        if user.role in {UserRole.EMPLOYEE, UserRole.BRANCH_MANAGER, UserRole.ADMIN}:
            return qs.all()
        return qs.filter(customer__user=user)

    def create(self, request, *args, **kwargs):
        serializer = CreatePaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        customer = CustomerService.ensure_profile_for_user(user=request.user)
        account = BankAccount.objects.get(
            pk=serializer.validated_data["account_id"], customer=customer
        )
        payment = PaymentService.process_gateway_payment(
            customer=customer,
            account=account,
            merchant_name=serializer.validated_data["merchant_name"],
            merchant_category=serializer.validated_data["merchant_category"],
            amount=serializer.validated_data["amount"],
            gateway_provider=serializer.validated_data["gateway_provider"],
            idempotency_key=serializer.validated_data.get("idempotency_key") or None,
            actor=request.user,
        )
        AuditService.log(
            actor=request.user,
            action="PAYMENT_CAPTURED",
            resource_type="PaymentGatewayTransaction",
            resource_id=str(payment.id),
            request=request,
        )
        return Response(
            PaymentGatewayTransactionSerializer(payment).data, status=status.HTTP_201_CREATED
        )

    @action(detail=True, methods=["post"], url_path="refund")
    def refund(self, request, pk=None):
        payment = self.get_object()
        amount = request.data.get("amount", str(payment.amount - payment.refunded_amount))
        reason = request.data.get("reason", "Customer requested refund")
        refund = PaymentService.process_refund(
            payment=payment,
            amount=amount,
            reason=reason,
            processed_by=request.user,
        )
        AuditService.log(
            actor=request.user,
            action="PAYMENT_REFUNDED",
            resource_type="Refund",
            resource_id=str(refund.id),
            request=request,
        )
        return Response(RefundSerializer(refund).data, status=status.HTTP_201_CREATED)


class RefundViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RefundSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["status"]

    def get_queryset(self):
        user = self.request.user
        qs = Refund.objects.select_related("payment", "payment__customer")
        if user.role in {UserRole.EMPLOYEE, UserRole.BRANCH_MANAGER, UserRole.ADMIN}:
            return qs.all()
        return qs.filter(payment__customer__user=user)
