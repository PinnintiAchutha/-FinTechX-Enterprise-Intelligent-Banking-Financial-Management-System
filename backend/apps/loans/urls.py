"""URL routes for loan products, EMI calculator, applications, and active loans."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import EMICalculatorView, LoanApplicationViewSet, LoanProductViewSet, LoanViewSet

router = DefaultRouter()
router.register("products", LoanProductViewSet, basename="loan-products")
router.register("applications", LoanApplicationViewSet, basename="loan-applications")
router.register("active", LoanViewSet, basename="active-loans")

urlpatterns = [
    path("emi-calculator/", EMICalculatorView.as_view(), name="emi-calculator"),
    path("", include(router.urls)),
]
