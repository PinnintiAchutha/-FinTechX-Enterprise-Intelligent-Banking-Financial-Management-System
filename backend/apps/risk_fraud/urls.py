"""URL routes for fraud alerts, credit scores, risk assessments, compliance, and ML insights."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ComplianceReportViewSet,
    CreditScoreViewSet,
    FraudAlertViewSet,
    MLInsightsView,
    RiskAssessmentViewSet,
)

router = DefaultRouter()
router.register("fraud-alerts", FraudAlertViewSet, basename="fraud-alerts")
router.register("credit-scores", CreditScoreViewSet, basename="credit-scores")
router.register("assessments", RiskAssessmentViewSet, basename="risk-assessments")
router.register("compliance", ComplianceReportViewSet, basename="compliance-reports")

urlpatterns = [
    path("ml-insights/", MLInsightsView.as_view(), name="ml-insights"),
    path("", include(router.urls)),
]
