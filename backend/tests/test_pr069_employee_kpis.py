"""Tests for employee operational KPI metrics (PR 069)."""
import pytest
from apps.analytics.employee_kpis import compute_employee_operations_kpis
from apps.operations.services import SupportService


@pytest.mark.django_db
def test_employee_operations_kpis(funded_account):
    ticket = SupportService.create_ticket(
        user=funded_account.customer.user, subject="Test", description="Desc"
    )
    SupportService.resolve_ticket(
        ticket=ticket, resolver=funded_account.customer.user, resolution_notes="Done"
    )
    kpis = compute_employee_operations_kpis()
    assert kpis["kyc_verification_rate_percent"] == 100.0
    assert kpis["ticket_resolution_rate_percent"] == 100.0
