"""URL routes for ledger and reconciliation."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import LedgerAccountViewSet, LedgerJournalViewSet, ReconciliationViewSet

router = DefaultRouter()
router.register("accounts", LedgerAccountViewSet, basename="ledger-accounts")
router.register("journals", LedgerJournalViewSet, basename="ledger-journals")
router.register("reconciliations", ReconciliationViewSet, basename="reconciliations")

urlpatterns = [
    path("", include(router.urls)),
]
