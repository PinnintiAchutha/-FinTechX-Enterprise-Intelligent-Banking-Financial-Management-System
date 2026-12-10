"""Views for BankAccounts, Deposits/Withdrawals, Fixed & Recurring Deposits, and Statements."""
from datetime import timedelta

from django.http import HttpResponse
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts_auth.models import UserRole
from apps.accounts_auth.permissions import IsEmployeeOrAbove
from apps.customers.services import CustomerService
from apps.operations.services import AuditService

from .models import AccountStatement, AccountStatus, BankAccount
from .serializers import (
    AccountStatementSerializer,
    BankAccountSerializer,
    CashOperationSerializer,
    OpenAccountSerializer,
    OpenFixedDepositSerializer,
    OpenRecurringDepositSerializer,
)
from .services import BankingService


class BankAccountViewSet(viewsets.ModelViewSet):
    serializer_class = BankAccountSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["account_type", "status", "branch"]
    search_fields = ["account_number", "nickname", "customer__customer_number"]

    def get_queryset(self):
        user = self.request.user
        qs = BankAccount.objects.select_related(
            "customer", "customer__user", "branch", "fixed_deposit_detail", "recurring_deposit_detail"
        )
        if user.role in {
            UserRole.EMPLOYEE,
            UserRole.BRANCH_MANAGER,
            UserRole.RISK_ANALYST,
            UserRole.ADMIN,
        }:
            return qs.all()
        return qs.filter(customer__user=user)

    def create(self, request, *args, **kwargs):
        serializer = OpenAccountSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        customer = CustomerService.ensure_profile_for_user(user=request.user)
        account = BankingService.open_account(
            customer=customer,
            account_type=serializer.validated_data["account_type"],
            initial_deposit=serializer.validated_data["initial_deposit"],
            nickname=serializer.validated_data["nickname"],
            actor=request.user,
        )
        AuditService.log(
            actor=request.user,
            action="BANK_ACCOUNT_OPENED",
            resource_type="BankAccount",
            resource_id=str(account.id),
            request=request,
        )
        return Response(BankAccountSerializer(account).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="deposit")
    def deposit(self, request, pk=None):
        account = self.get_object()
        serializer = CashOperationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tx = BankingService.deposit(
            account=account,
            amount=serializer.validated_data["amount"],
            description=serializer.validated_data["description"],
            actor=request.user,
            idempotency_key=serializer.validated_data.get("idempotency_key") or None,
        )
        AuditService.log(
            actor=request.user,
            action="ACCOUNT_DEPOSIT",
            resource_type="BankAccount",
            resource_id=str(account.id),
            request=request,
            metadata={"reference": tx.reference, "amount": str(tx.amount)},
        )
        return Response(
            {"transaction_reference": tx.reference, "new_balance": str(tx.balance_after)},
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"], url_path="withdraw")
    def withdraw(self, request, pk=None):
        account = self.get_object()
        serializer = CashOperationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tx = BankingService.withdraw(
            account=account,
            amount=serializer.validated_data["amount"],
            description=serializer.validated_data["description"],
            actor=request.user,
            idempotency_key=serializer.validated_data.get("idempotency_key") or None,
        )
        AuditService.log(
            actor=request.user,
            action="ACCOUNT_WITHDRAWAL",
            resource_type="BankAccount",
            resource_id=str(account.id),
            request=request,
            metadata={"reference": tx.reference, "amount": str(tx.amount)},
        )
        return Response(
            {"transaction_reference": tx.reference, "new_balance": str(tx.balance_after)},
            status=status.HTTP_201_CREATED,
        )

    @action(detail=False, methods=["post"], url_path="open-fixed-deposit")
    def open_fixed_deposit(self, request):
        serializer = OpenFixedDepositSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        customer = CustomerService.ensure_profile_for_user(user=request.user)
        source = BankAccount.objects.get(
            pk=serializer.validated_data["source_account_id"], customer=customer
        )
        fd = BankingService.open_fixed_deposit(
            customer=customer,
            source_account=source,
            principal_amount=serializer.validated_data["principal_amount"],
            tenure_months=serializer.validated_data["tenure_months"],
            auto_renew=serializer.validated_data["auto_renew"],
            actor=request.user,
        )
        return Response(BankAccountSerializer(fd).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["post"], url_path="open-recurring-deposit")
    def open_recurring_deposit(self, request):
        serializer = OpenRecurringDepositSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        customer = CustomerService.ensure_profile_for_user(user=request.user)
        source = BankAccount.objects.get(
            pk=serializer.validated_data["source_account_id"], customer=customer
        )
        rd = BankingService.open_recurring_deposit(
            customer=customer,
            source_account=source,
            monthly_installment=serializer.validated_data["monthly_installment"],
            tenure_months=serializer.validated_data["tenure_months"],
        )
        return Response(BankAccountSerializer(rd).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="pay-rd-installment")
    def pay_rd_installment(self, request, pk=None):
        rd_account = self.get_object()
        detail = BankingService.pay_rd_installment(rd_account=rd_account)
        return Response(
            {
                "installments_paid": detail.installments_paid,
                "tenure_months": detail.tenure_months,
                "next_due_date": str(detail.next_due_date),
            }
        )

    @action(detail=True, methods=["post"], url_path="freeze", permission_classes=[IsEmployeeOrAbove])
    def freeze(self, request, pk=None):
        account = self.get_object()
        updated = BankingService.set_account_status(
            account=account,
            status=AccountStatus.FROZEN,
            reason=request.data.get("reason", "Frozen by compliance/staff"),
        )
        AuditService.log(
            actor=request.user,
            action="ACCOUNT_FROZEN",
            resource_type="BankAccount",
            resource_id=str(account.id),
            request=request,
        )
        return Response(BankAccountSerializer(updated).data)

    @action(detail=True, methods=["post"], url_path="unfreeze", permission_classes=[IsEmployeeOrAbove])
    def unfreeze(self, request, pk=None):
        account = self.get_object()
        updated = BankingService.set_account_status(
            account=account,
            status=AccountStatus.ACTIVE,
            reason="",
        )
        AuditService.log(
            actor=request.user,
            action="ACCOUNT_UNFROZEN",
            resource_type="BankAccount",
            resource_id=str(account.id),
            request=request,
        )
        return Response(BankAccountSerializer(updated).data)

    @action(detail=True, methods=["post"], url_path="generate-statement")
    def generate_statement(self, request, pk=None):
        account = self.get_object()
        today = timezone.now().date()
        start_str = request.data.get("period_start")
        end_str = request.data.get("period_end")
        period_start = (
            timezone.datetime.fromisoformat(start_str).date()
            if start_str
            else (today - timedelta(days=30))
        )
        period_end = (
            timezone.datetime.fromisoformat(end_str).date() if end_str else today
        )
        stmt = BankingService.generate_statement(
            account=account, period_start=period_start, period_end=period_end
        )
        return Response(AccountStatementSerializer(stmt).data, status=status.HTTP_201_CREATED)


class AccountStatementViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = AccountStatementSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = AccountStatement.objects.select_related("account", "account__customer")
        if user.role in {UserRole.EMPLOYEE, UserRole.BRANCH_MANAGER, UserRole.ADMIN}:
            return qs.all()
        return qs.filter(account__customer__user=user)

    @action(detail=True, methods=["get"], url_path="pdf")
    def download_pdf(self, request, pk=None):
        stmt = self.get_object()
        pdf_bytes = BankingService.render_statement_pdf(stmt)
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="{stmt.statement_number}.pdf"'
        return response
