"""Tests for Budgets, Expenses, Notifications, Support Tickets, and Audit Logs."""
from decimal import Decimal

import pytest
from apps.accounts_auth.models import UserRole
from apps.accounts_auth.services import AuthService
from apps.finance.models import Budget, ExpenseCategory
from apps.finance.services import ExpenseService
from apps.operations.models import AuditLog, Notification, TicketStatus
from django.utils import timezone


@pytest.mark.django_db
class TestFinanceAndOperations:
    def test_budget_alert_triggers_notification_when_threshold_reached(
        self, customer_profile, funded_account
    ):
        today = timezone.now().date()
        Budget.objects.create(
            customer=customer_profile,
            category=ExpenseCategory.DINING,
            month=today.month,
            year=today.year,
            limit_amount=Decimal("200.00"),
            alert_threshold_percent=80,
        )
        ExpenseService.record_expense(
            customer=customer_profile,
            account=funded_account,
            category=ExpenseCategory.DINING,
            merchant="Bistro One",
            amount=Decimal("170.00"),
        )
        assert Notification.objects.filter(
            user=customer_profile.user, category="BUDGET"
        ).exists()

        summary = ExpenseService.get_budget_summary(
            customer=customer_profile, month=today.month, year=today.year
        )
        assert summary[0]["status"] == "WARNING"

    def test_support_ticket_lifecycle_and_notifications(self, api_client, role_clients, customer_profile):
        tokens = AuthService.issue_tokens(customer_profile.user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")

        create_res = api_client.post(
            "/api/v1/operations/support-tickets/",
            {
                "subject": "Wire limit inquiry",
                "description": "Need higher temporary wire cap.",
                "category": "TRANSFERS",
                "priority": "HIGH",
            },
            format="json",
        )
        assert create_res.status_code == 201
        ticket_id = create_res.data["id"]

        emp_client, _ = role_clients[UserRole.EMPLOYEE]
        reply_res = emp_client.post(
            f"/api/v1/operations/support-tickets/{ticket_id}/reply/",
            {"body": "Reviewing your request now."},
            format="json",
        )
        assert reply_res.status_code == 200
        assert reply_res.data["status"] == TicketStatus.IN_PROGRESS

        resolve_res = emp_client.post(
            f"/api/v1/operations/support-tickets/{ticket_id}/resolve/",
            {"resolution_notes": "Limit increase approved."},
            format="json",
        )
        assert resolve_res.status_code == 200
        assert resolve_res.data["status"] == TicketStatus.RESOLVED

        # Notifications mark-all-read
        mark_res = api_client.post("/api/v1/operations/notifications/mark-all-read/")
        assert mark_res.status_code == 200
        assert AuditLog.objects.filter(action="SUPPORT_TICKET_RESOLVED").exists()
