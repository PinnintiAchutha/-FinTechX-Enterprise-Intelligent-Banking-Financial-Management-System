"""Tests for support ticket SLA tracker (PR 059)."""
from datetime import timedelta

import pytest
from apps.operations.models import TicketPriority
from apps.operations.services import SupportService
from apps.operations.sla import compute_ticket_sla_status
from django.utils import timezone


@pytest.mark.django_db
def test_support_ticket_sla_classification(customer_user):
    ticket = SupportService.create_ticket(
        user=customer_user,
        subject="Urgent lock",
        description="Cannot transfer",
        priority=TicketPriority.URGENT,
    )
    on_time = compute_ticket_sla_status(ticket, now=ticket.created_at + timedelta(hours=1))
    assert on_time["sla_status"] == "ON_TIME"

    at_risk = compute_ticket_sla_status(ticket, now=ticket.created_at + timedelta(hours=3, minutes=30))
    assert at_risk["sla_status"] == "AT_RISK"

    breached = compute_ticket_sla_status(ticket, now=ticket.created_at + timedelta(hours=5))
    assert breached["sla_status"] == "BREACHED"
    assert timezone.now() is not None
