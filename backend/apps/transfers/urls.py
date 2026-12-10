"""URL routes for transfers, beneficiaries, transactions, and scheduled transfers."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    BeneficiaryViewSet,
    ExecuteTransferView,
    ScheduledTransferViewSet,
    TransactionViewSet,
)

router = DefaultRouter()
router.register("beneficiaries", BeneficiaryViewSet, basename="beneficiaries")
router.register("transactions", TransactionViewSet, basename="transactions")
router.register("scheduled", ScheduledTransferViewSet, basename="scheduled-transfers")

urlpatterns = [
    path("execute/", ExecuteTransferView.as_view(), name="execute-transfer"),
    path("", include(router.urls)),
]
