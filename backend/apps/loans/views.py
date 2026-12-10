"""Views for Loan Products, EMI Calculator, Loan Applications, and Active Loans."""
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts_auth.models import UserRole
from apps.accounts_auth.permissions import IsEmployeeOrAbove
from apps.banking.models import BankAccount
from apps.customers.services import CustomerService
from apps.operations.services import AuditService

from .models import Loan, LoanApplication, LoanProduct
from .serializers import (
    EMICalculatorSerializer,
    EMIScheduleSerializer,
    LoanApplicationSerializer,
    LoanProductSerializer,
    LoanSerializer,
)
from .services import LoanService, calculate_emi_schedule


class EMICalculatorView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = EMICalculatorSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = calculate_emi_schedule(
            principal=serializer.validated_data["principal"],
            annual_rate=serializer.validated_data["annual_interest_rate"],
            tenure_months=serializer.validated_data["tenure_months"],
        )
        return Response(result)


class LoanProductViewSet(viewsets.ModelViewSet):
    queryset = LoanProduct.objects.filter(is_active=True)
    serializer_class = LoanProductSerializer

    def get_permissions(self):
        if self.action in {"list", "retrieve"}:
            return [IsAuthenticated()]
        return [IsEmployeeOrAbove()]

    def list(self, request, *args, **kwargs):
        LoanService.ensure_default_products()
        return super().list(request, *args, **kwargs)


class LoanApplicationViewSet(viewsets.ModelViewSet):
    serializer_class = LoanApplicationSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["status", "product"]

    def get_queryset(self):
        user = self.request.user
        qs = LoanApplication.objects.select_related("customer", "customer__user", "product")
        if user.role in {
            UserRole.EMPLOYEE,
            UserRole.BRANCH_MANAGER,
            UserRole.RISK_ANALYST,
            UserRole.ADMIN,
        }:
            return qs.all()
        return qs.filter(customer__user=user)

    def create(self, request, *args, **kwargs):
        LoanService.ensure_default_products()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        customer = CustomerService.ensure_profile_for_user(user=request.user)
        app = LoanService.submit_application(
            customer=customer,
            product=serializer.validated_data["product"],
            disbursement_account=serializer.validated_data["disbursement_account"],
            requested_amount=serializer.validated_data["requested_amount"],
            tenure_months=serializer.validated_data["tenure_months"],
            purpose=serializer.validated_data["purpose"],
            annual_income_declared=serializer.validated_data["annual_income_declared"],
            existing_monthly_debt=serializer.validated_data.get("existing_monthly_debt", "0.00"),
        )
        AuditService.log(
            actor=request.user,
            action="LOAN_APPLICATION_SUBMITTED",
            resource_type="LoanApplication",
            resource_id=str(app.id),
            request=request,
        )
        return Response(LoanApplicationSerializer(app).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="decide", permission_classes=[IsEmployeeOrAbove])
    def decide(self, request, pk=None):
        app = self.get_object()
        decision = request.data.get("decision", "").upper()
        notes = request.data.get("notes", "")
        updated = LoanService.decide_and_disburse(
            application=app, reviewer=request.user, decision=decision, notes=notes
        )
        AuditService.log(
            actor=request.user,
            action=f"LOAN_APPLICATION_{decision}",
            resource_type="LoanApplication",
            resource_id=str(app.id),
            request=request,
        )
        return Response(LoanApplicationSerializer(updated).data)


class LoanViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = LoanSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["status"]

    def get_queryset(self):
        user = self.request.user
        qs = Loan.objects.select_related(
            "customer", "customer__user", "application__product"
        ).prefetch_related("emi_schedule")
        if user.role in {
            UserRole.EMPLOYEE,
            UserRole.BRANCH_MANAGER,
            UserRole.RISK_ANALYST,
            UserRole.ADMIN,
        }:
            return qs.all()
        return qs.filter(customer__user=user)

    @action(detail=True, methods=["post"], url_path="pay-emi")
    def pay_emi(self, request, pk=None):
        loan = self.get_object()
        source_id = request.data.get("source_account_id") or str(loan.disbursement_account_id)
        source_account = BankAccount.objects.get(pk=source_id)
        installment = LoanService.pay_next_emi(
            loan=loan, source_account=source_account, actor=request.user
        )
        AuditService.log(
            actor=request.user,
            action="LOAN_EMI_PAID",
            resource_type="Loan",
            resource_id=str(loan.id),
            request=request,
            metadata={"installment": installment.installment_number},
        )
        return Response(EMIScheduleSerializer(installment).data)
