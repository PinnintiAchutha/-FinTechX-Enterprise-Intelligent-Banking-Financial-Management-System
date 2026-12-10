"""Comprehensive API integration, ownership isolation, Celery tasks, and analytics tests."""
from datetime import timedelta
from decimal import Decimal

import pytest
from apps.accounts_auth.models import UserRole
from apps.accounts_auth.services import AuthService
from apps.banking.tasks import accrue_daily_interest
from apps.cards.models import CardNetwork, CardType
from apps.cards.services import CardService
from apps.ledger.models import EntrySide, LedgerAccount, LedgerAccountCategory
from apps.ledger.services import JournalLeg, LedgerService
from apps.ledger.tasks import run_daily_reconciliation
from apps.loans.tasks import process_overdue_emis
from apps.transfers.tasks import execute_due_scheduled_transfers
from config.settings.base import parse_database_url
from django.utils import timezone


@pytest.mark.django_db
class TestSystemAndCeleryTasks:
    def test_health_and_schema_endpoints(self, api_client):
        health = api_client.get("/health/")
        assert health.status_code == 200
        assert health.data if hasattr(health, "data") else b"healthy" in health.content
        assert api_client.get("/api/schema/").status_code == 200

    @pytest.mark.parametrize(
        "url,expected_engine",
        [
            ("sqlite:///db.sqlite3", "django.db.backends.sqlite3"),
            (
                "postgres://fintechx:secret@dbhost:5433/fintechx_db",
                "django.db.backends.postgresql",
            ),
        ],
    )
    def test_parse_database_url(self, url, expected_engine):
        cfg = parse_database_url(url)
        assert cfg["ENGINE"] == expected_engine

    def test_celery_task_wrappers_execute_cleanly(self, funded_account):
        assert accrue_daily_interest() >= 1
        assert execute_due_scheduled_transfers() == 0
        assert "MATCHED" in run_daily_reconciliation() or "REC-" in run_daily_reconciliation()
        assert process_overdue_emis() >= 0


@pytest.mark.django_db
class TestExtendedRESTEndpoints:
    def test_banking_fd_rd_and_statement_api_endpoints(self, api_client, funded_account):
        tokens = AuthService.issue_tokens(funded_account.customer.user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")

        fd = api_client.post(
            "/api/v1/banking/accounts/open-fixed-deposit/",
            {
                "source_account_id": str(funded_account.id),
                "principal_amount": "2000.00",
                "tenure_months": 12,
                "auto_renew": True,
            },
            format="json",
        )
        assert fd.status_code == 201

        rd = api_client.post(
            "/api/v1/banking/accounts/open-recurring-deposit/",
            {
                "source_account_id": str(funded_account.id),
                "monthly_installment": "250.00",
                "tenure_months": 12,
            },
            format="json",
        )
        assert rd.status_code == 201
        rd_id = rd.data["id"]

        pay_rd = api_client.post(f"/api/v1/banking/accounts/{rd_id}/pay-rd-installment/")
        assert pay_rd.status_code == 200
        assert pay_rd.data["installments_paid"] == 2

        stmt = api_client.post(f"/api/v1/banking/accounts/{funded_account.id}/generate-statement/", {}, format="json")
        assert stmt.status_code == 201

    def test_scheduled_transfer_api_crud_and_process_due(
        self, api_client, funded_account, second_customer_account
    ):
        tokens = AuthService.issue_tokens(funded_account.customer.user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")

        create_res = api_client.post(
            "/api/v1/transfers/scheduled/",
            {
                "source_account": str(funded_account.id),
                "destination_account_number": second_customer_account.account_number,
                "amount": "120.00",
                "frequency": "MONTHLY",
                "next_run_at": (timezone.now() - timedelta(minutes=2)).isoformat(),
                "description": "Rent autopay",
            },
            format="json",
        )
        assert create_res.status_code == 201
        sched_id = create_res.data["id"]

        pause_res = api_client.post(f"/api/v1/transfers/scheduled/{sched_id}/toggle-pause/")
        assert pause_res.status_code == 200
        assert pause_res.data["status"] == "PAUSED"

        resume_res = api_client.post(f"/api/v1/transfers/scheduled/{sched_id}/toggle-pause/")
        assert resume_res.status_code == 200
        assert resume_res.data["status"] == "ACTIVE"

        proc_res = api_client.post("/api/v1/transfers/scheduled/process-due/")
        assert proc_res.status_code == 200
        assert proc_res.data["processed_count"] == 1

    def test_card_controls_repay_and_block_endpoints(self, api_client, funded_account):
        card = CardService.issue_card(
            customer=funded_account.customer,
            account=funded_account,
            card_type=CardType.CREDIT,
            network=CardNetwork.VISA,
            pin="1234",
            credit_limit=Decimal("5000.00"),
        )
        CardService.charge_card(card=card, amount=Decimal("200.00"), merchant_name="TechStore")

        tokens = AuthService.issue_tokens(funded_account.customer.user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")

        ctrl = api_client.post(
            f"/api/v1/cards/{card.id}/controls/",
            {"international_enabled": True, "daily_limit": "3500.00"},
            format="json",
        )
        assert ctrl.status_code == 200
        assert ctrl.data["international_enabled"] is True

        pin_res = api_client.post(
            f"/api/v1/cards/{card.id}/change-pin/",
            {"current_pin": "1234", "new_pin": "4567"},
            format="json",
        )
        assert pin_res.status_code == 200

        repay_res = api_client.post(
            f"/api/v1/cards/{card.id}/repay/", {"amount": "200.00"}, format="json"
        )
        assert repay_res.status_code == 200
        assert repay_res.data["outstanding_credit_balance"] == "0.00"

        blk = api_client.post(f"/api/v1/cards/{card.id}/block/")
        assert blk.status_code == 200
        assert blk.data["status"] == "BLOCKED"

    def test_risk_predict_and_finance_budgets_api(self, api_client, funded_account):
        tokens = AuthService.issue_tokens(funded_account.customer.user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")

        cs = api_client.post("/api/v1/risk/credit-scores/predict/", {}, format="json")
        assert cs.status_code == 201
        ra = api_client.post("/api/v1/risk/assessments/run/", {}, format="json")
        assert ra.status_code == 201

        today = timezone.now().date()
        b_res = api_client.post(
            "/api/v1/finance/budgets/",
            {
                "category": "GROCERIES",
                "month": today.month,
                "year": today.year,
                "limit_amount": "500.00",
                "alert_threshold_percent": 80,
            },
            format="json",
        )
        assert b_res.status_code == 201

        e_res = api_client.post(
            "/api/v1/finance/expenses/",
            {
                "account": str(funded_account.id),
                "category": "GROCERIES",
                "merchant": "FreshMart",
                "amount": "125.00",
            },
            format="json",
        )
        assert e_res.status_code == 201
        assert api_client.get("/api/v1/finance/budgets/summary/").status_code == 200
        assert api_client.get("/api/v1/finance/expenses/category-breakdown/").status_code == 200

    @pytest.mark.parametrize(
        "role",
        [
            UserRole.CUSTOMER,
            UserRole.EMPLOYEE,
            UserRole.BRANCH_MANAGER,
            UserRole.RISK_ANALYST,
            UserRole.ADMIN,
        ],
    )
    def test_dashboard_summary_endpoint_for_every_role(self, role_clients, role):
        client, _ = role_clients[role]
        res = client.get("/api/v1/analytics/dashboard/")
        assert res.status_code == 200
        assert res.data["role"] == role

    def test_customer_profile_me_and_ledger_account_categories(self, role_clients):
        cust_client, _ = role_clients[UserRole.CUSTOMER]
        me = cust_client.get("/api/v1/customers/profiles/me/")
        assert me.status_code == 200
        upd = cust_client.patch(
            "/api/v1/customers/profiles/me/",
            {"city": "Seattle", "occupation": "Principal Architect"},
            format="json",
        )
        assert upd.status_code == 200
        assert upd.data["city"] == "Seattle"

        # Verify Revenue/Expense/Equity ledger mechanics
        eq, _ = LedgerAccount.objects.get_or_create(
            code="3000-EQUITY-TEST",
            defaults={"name": "Capital", "category": LedgerAccountCategory.EQUITY},
        )
        LedgerService.post_journal(
            event_type="EQUITY_TEST",
            description="Test capital",
            legs=[
                JournalLeg("1000-CASH-VAULT", EntrySide.DEBIT, Decimal("100.00")),
                JournalLeg("3000-EQUITY-TEST", EntrySide.CREDIT, Decimal("100.00")),
            ],
        )
        eq.refresh_from_db()
        assert eq.balance == Decimal("100.00")
