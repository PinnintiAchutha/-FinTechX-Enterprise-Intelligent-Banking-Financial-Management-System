"""Tests for admin audit event breakdown analytics (PR 072)."""
import pytest
from apps.analytics.admin_audit_kpis import compute_audit_event_breakdown
from apps.operations.services import AuditService


@pytest.mark.django_db
def test_audit_event_breakdown(customer_user):
    AuditService.log(actor=customer_user, action="USER_LOGIN", resource_type="User", resource_id="1")
    AuditService.log(actor=customer_user, action="USER_LOGIN", resource_type="User", resource_id="1")
    rows = compute_audit_event_breakdown()
    assert rows[0]["action"] == "USER_LOGIN"
    assert rows[0]["count"] == 2
