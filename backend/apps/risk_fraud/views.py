"""Views for Fraud Alerts, ML Predictions, Risk Assessments, and Compliance Reports."""
from datetime import timedelta

from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts_auth.models import UserRole
from apps.accounts_auth.permissions import IsEmployeeOrAbove, IsRiskAnalystOrAdmin
from apps.customers.models import Customer
from apps.customers.services import CustomerService
from apps.ml_engine.services import get_model_metrics
from apps.operations.services import AuditService

from .models import ComplianceReport, CreditScoreRecord, FraudAlert, RiskAssessment
from .serializers import (
    ComplianceReportSerializer,
    CreditScoreRecordSerializer,
    FraudAlertSerializer,
    RiskAssessmentSerializer,
)
from .services import RiskFraudService


class FraudAlertViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = FraudAlertSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["severity", "status"]
    search_fields = ["alert_reference", "customer__customer_number"]

    def get_queryset(self):
        user = self.request.user
        qs = FraudAlert.objects.select_related("customer", "customer__user", "account")
        if user.role in {UserRole.RISK_ANALYST, UserRole.BRANCH_MANAGER, UserRole.ADMIN, UserRole.EMPLOYEE}:
            return qs.all()
        return qs.filter(customer__user=user)

    @action(detail=True, methods=["post"], url_path="resolve", permission_classes=[IsRiskAnalystOrAdmin])
    def resolve(self, request, pk=None):
        alert = self.get_object()
        updated = RiskFraudService.resolve_fraud_alert(
            alert=alert,
            analyst=request.user,
            status=request.data.get("status", "FALSE_POSITIVE"),
            notes=request.data.get("notes", ""),
        )
        AuditService.log(
            actor=request.user,
            action="FRAUD_ALERT_RESOLVED",
            resource_type="FraudAlert",
            resource_id=str(alert.id),
            request=request,
        )
        return Response(FraudAlertSerializer(updated).data)


class CreditScoreViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = CreditScoreRecordSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = CreditScoreRecord.objects.select_related("customer", "customer__user")
        if user.role in {UserRole.RISK_ANALYST, UserRole.BRANCH_MANAGER, UserRole.ADMIN, UserRole.EMPLOYEE}:
            return qs.all()
        return qs.filter(customer__user=user)

    @action(detail=False, methods=["post"], url_path="predict")
    def predict(self, request):
        customer_id = request.data.get("customer_id")
        if customer_id and request.user.role != UserRole.CUSTOMER:
            customer = Customer.objects.get(pk=customer_id)
        else:
            customer = CustomerService.ensure_profile_for_user(user=request.user)
        record = RiskFraudService.compute_credit_score(customer)
        return Response(CreditScoreRecordSerializer(record).data, status=status.HTTP_201_CREATED)


class RiskAssessmentViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RiskAssessmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = RiskAssessment.objects.select_related("customer", "customer__user")
        if user.role in {UserRole.RISK_ANALYST, UserRole.BRANCH_MANAGER, UserRole.ADMIN, UserRole.EMPLOYEE}:
            return qs.all()
        return qs.filter(customer__user=user)

    @action(detail=False, methods=["post"], url_path="run")
    def run_assessment(self, request):
        customer_id = request.data.get("customer_id")
        if customer_id and request.user.role != UserRole.CUSTOMER:
            customer = Customer.objects.get(pk=customer_id)
        else:
            customer = CustomerService.ensure_profile_for_user(user=request.user)
        assessment = RiskFraudService.assess_customer_risk(
            customer=customer, analyst=request.user
        )
        return Response(RiskAssessmentSerializer(assessment).data, status=status.HTTP_201_CREATED)


class ComplianceReportViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ComplianceReport.objects.all()
    serializer_class = ComplianceReportSerializer
    permission_classes = [IsEmployeeOrAbove]
    filterset_fields = ["report_type"]

    @action(detail=False, methods=["post"], url_path="generate")
    def generate(self, request):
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
        report = RiskFraudService.generate_compliance_report(
            period_start=period_start,
            period_end=period_end,
            report_type=request.data.get("report_type", "AML_SUMMARY"),
            actor=request.user,
        )
        AuditService.log(
            actor=request.user,
            action="COMPLIANCE_REPORT_GENERATED",
            resource_type="ComplianceReport",
            resource_id=str(report.id),
            request=request,
        )
        return Response(ComplianceReportSerializer(report).data, status=status.HTTP_201_CREATED)


class MLInsightsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        customer = CustomerService.ensure_profile_for_user(user=request.user)
        budget_advice = RiskFraudService.get_financial_behavior_and_budget_advice(customer)
        latest_credit = CreditScoreRecord.objects.filter(customer=customer).first()
        if not latest_credit:
            latest_credit = RiskFraudService.compute_credit_score(customer)
        latest_assessment = RiskAssessment.objects.filter(customer=customer).first()
        if not latest_assessment:
            latest_assessment = RiskFraudService.assess_customer_risk(customer=customer)

        return Response(
            {
                "model_metrics": get_model_metrics(),
                "credit_score": CreditScoreRecordSerializer(latest_credit).data,
                "risk_assessment": RiskAssessmentSerializer(latest_assessment).data,
                "budget_recommendations": budget_advice,
            }
        )
