"""URL routes for role-specific dashboards and financial analytics."""
from django.urls import path

from .views import (
    AdminAnalyticsView,
    BranchManagerAnalyticsView,
    CustomerAnalyticsView,
    DashboardSummaryView,
    EmployeeAnalyticsView,
    RiskAnalystAnalyticsView,
)

urlpatterns = [
    path("dashboard/", DashboardSummaryView.as_view(), name="dashboard-summary"),
    path("customer/", CustomerAnalyticsView.as_view(), name="analytics-customer"),
    path("employee/", EmployeeAnalyticsView.as_view(), name="analytics-employee"),
    path("branch-manager/", BranchManagerAnalyticsView.as_view(), name="analytics-branch-manager"),
    path("risk-analyst/", RiskAnalystAnalyticsView.as_view(), name="analytics-risk-analyst"),
    path("admin/", AdminAnalyticsView.as_view(), name="analytics-admin"),
]
