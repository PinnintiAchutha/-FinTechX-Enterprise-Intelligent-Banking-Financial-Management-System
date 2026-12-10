"""URL routes for core banking accounts and statements."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AccountStatementViewSet, BankAccountViewSet

router = DefaultRouter()
router.register("accounts", BankAccountViewSet, basename="bank-accounts")
router.register("statements", AccountStatementViewSet, basename="account-statements")

urlpatterns = [
    path("", include(router.urls)),
]
