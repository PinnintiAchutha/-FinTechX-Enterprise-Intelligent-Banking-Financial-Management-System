"""Tests verifying AuditLog and Notification composite indexes (PR 033)."""
from apps.operations.models import AuditLog, Notification


def test_operations_composite_indexes_defined():
    audit_fields = [tuple(idx.fields) for idx in AuditLog._meta.indexes]
    notif_fields = [tuple(idx.fields) for idx in Notification._meta.indexes]
    assert ("actor", "created_at") in audit_fields
    assert ("user", "is_read", "created_at") in notif_fields
