"""Views for double-entry accounting ledger and reconciliation."""
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts_auth.permissions import IsEmployeeOrAbove
from apps.operations.services import AuditService

from .models import LedgerAccount, LedgerJournal, ReconciliationRecord
from .serializers import (
    LedgerAccountSerializer,
    LedgerJournalSerializer,
    ReconciliationRecordSerializer,
)
from .services import LedgerService, ReconciliationService


class LedgerAccountViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = LedgerAccount.objects.all()
    serializer_class = LedgerAccountSerializer
    permission_classes = [IsEmployeeOrAbove]

    def list(self, request, *args, **kwargs):
        LedgerService.ensure_chart_of_accounts()
        return super().list(request, *args, **kwargs)


class LedgerJournalViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = LedgerJournal.objects.prefetch_related("entries__ledger_account").all()
    serializer_class = LedgerJournalSerializer
    permission_classes = [IsEmployeeOrAbove]
    filterset_fields = ["event_type"]
    search_fields = ["journal_reference", "related_reference", "description"]


class ReconciliationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ReconciliationRecord.objects.all()
    serializer_class = ReconciliationRecordSerializer
    permission_classes = [IsEmployeeOrAbove]
    filterset_fields = ["status", "reconciliation_date"]

    @action(detail=False, methods=["post"], url_path="run")
    def run_now(self, request):
        record = ReconciliationService.run_reconciliation(
            triggered_by=request.user,
            notes=request.data.get("notes", "Manual reconciliation trigger"),
        )
        AuditService.log(
            actor=request.user,
            action="RECONCILIATION_EXECUTED",
            resource_type="ReconciliationRecord",
            resource_id=str(record.id),
            request=request,
            metadata={"status": record.status, "variance": str(record.variance_amount)},
        )
        return Response(ReconciliationRecordSerializer(record).data, status=status.HTTP_201_CREATED)
