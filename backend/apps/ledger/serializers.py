"""Serializers for Ledger accounts, journals, entries, and reconciliation."""
from rest_framework import serializers

from .models import LedgerAccount, LedgerEntry, LedgerJournal, ReconciliationRecord


class LedgerAccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = LedgerAccount
        fields = ["id", "code", "name", "category", "balance", "is_system", "updated_at"]


class LedgerEntrySerializer(serializers.ModelSerializer):
    account_code = serializers.CharField(source="ledger_account.code", read_only=True)
    account_name = serializers.CharField(source="ledger_account.name", read_only=True)

    class Meta:
        model = LedgerEntry
        fields = ["id", "ledger_account", "account_code", "account_name", "side", "amount", "memo"]


class LedgerJournalSerializer(serializers.ModelSerializer):
    entries = LedgerEntrySerializer(many=True, read_only=True)

    class Meta:
        model = LedgerJournal
        fields = [
            "id",
            "journal_reference",
            "event_type",
            "description",
            "total_amount",
            "related_reference",
            "entries",
            "created_at",
        ]


class ReconciliationRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReconciliationRecord
        fields = [
            "id",
            "run_reference",
            "reconciliation_date",
            "total_debits",
            "total_credits",
            "customer_subledger_total",
            "gl_deposits_total",
            "variance_amount",
            "status",
            "notes",
            "created_at",
        ]
