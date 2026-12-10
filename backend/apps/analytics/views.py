"""Views for role-specific banking dashboards and financial analytics."""
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts_auth.models import UserRole
from apps.accounts_auth.permissions import (
    IsAdminRole,
    IsBranchManagerOrAdmin,
    IsEmployeeOrAbove,
    IsRiskAnalystOrAdmin,
)

from .services import AnalyticsService


class DashboardSummaryView(APIView):
    """Returns the dashboard payload tailored to the authenticated user's role."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        role = request.user.role
        if role == UserRole.ADMIN:
            return Response(AnalyticsService.admin_dashboard())
        if role == UserRole.RISK_ANALYST:
            return Response(AnalyticsService.risk_analyst_dashboard())
        if role == UserRole.BRANCH_MANAGER:
            return Response(AnalyticsService.branch_manager_dashboard())
        if role == UserRole.EMPLOYEE:
            return Response(AnalyticsService.employee_dashboard())
        return Response(AnalyticsService.customer_dashboard(request.user))


class CustomerAnalyticsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(AnalyticsService.customer_dashboard(request.user))


class EmployeeAnalyticsView(APIView):
    permission_classes = [IsEmployeeOrAbove]

    def get(self, request):
        return Response(AnalyticsService.employee_dashboard())


class BranchManagerAnalyticsView(APIView):
    permission_classes = [IsBranchManagerOrAdmin]

    def get(self, request):
        return Response(AnalyticsService.branch_manager_dashboard())


class RiskAnalystAnalyticsView(APIView):
    permission_classes = [IsRiskAnalystOrAdmin]

    def get(self, request):
        return Response(AnalyticsService.risk_analyst_dashboard())


class AdminAnalyticsView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        return Response(AnalyticsService.admin_dashboard())
