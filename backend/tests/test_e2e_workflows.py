"""End-to-end multi-step banking workflows verifying API + DB + Ledger + ML integration."""
from decimal import Decimal

import pytest
from apps.accounts_auth.models import UserRole
from apps.ledger.models import ReconciliationStatus
from apps.ledger.services import ReconciliationService


@pytest.mark.integration
@pytest.mark.django_db
class TestEndToEndBankingWorkflows:
    def test_full_customer_journey_and_reconciliation(self, api_client, role_clients):
        # 1. Register customer
        reg = api_client.post(
            "/api/v1/auth/register/",
            {
                "email": "e2e_client@fintechx.test",
                "username": "e2e_client",
                "password": "Enterprise@2026!",
                "first_name": "Jordan",
                "last_name": "Hayes",
            },
            format="json",
        )
        assert reg.status_code == 201
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {reg.data['tokens']['access']}")

        # 2. Submit KYC & verify via Employee
        kyc = api_client.post(
            "/api/v1/customers/kyc/",
            {"document_type": "PASSPORT", "document_number": "E2E992104"},
            format="json",
        )
        assert kyc.status_code == 201
        emp_client, _ = role_clients[UserRole.EMPLOYEE]
        assert (
            emp_client.post(
                f"/api/v1/customers/kyc/{kyc.data['id']}/review/",
                {"decision": "VERIFIED"},
                format="json",
            ).status_code
            == 200
        )

        # 3. Open Savings & Current accounts with deposits
        sav = api_client.post(
            "/api/v1/banking/accounts/",
            {"account_type": "SAVINGS", "initial_deposit": "8000.00", "nickname": "E2E Savings"},
            format="json",
        )
        cur = api_client.post(
            "/api/v1/banking/accounts/",
            {"account_type": "CURRENT", "initial_deposit": "3000.00", "nickname": "E2E Checking"},
            format="json",
        )
        assert sav.status_code == 201 and cur.status_code == 201

        # 4. Internal transfer between own accounts
        trf = api_client.post(
            "/api/v1/transfers/execute/",
            {
                "source_account_id": sav.data["id"],
                "destination_account_number": cur.data["account_number"],
                "amount": "1000.00",
                "idempotency_key": "e2e-trf-1",
                "channel": "WEB",
            },
            format="json",
        )
        assert trf.status_code == 201

        # 5. Issue Debit card, make purchase, pay merchant, refund partially
        card = api_client.post(
            "/api/v1/cards/",
            {"account_id": cur.data["id"], "card_type": "DEBIT", "network": "VISA", "pin": "1122"},
            format="json",
        )
        assert card.status_code == 201
        assert (
            api_client.post(
                f"/api/v1/cards/{card.data['id']}/charge/",
                {"amount": "150.00", "merchant_name": "E2E Market", "category": "GROCERIES"},
                format="json",
            ).status_code
            == 201
        )
        pay = api_client.post(
            "/api/v1/payments/gateway/",
            {
                "account_id": cur.data["id"],
                "merchant_name": "E2E Fiber",
                "merchant_category": "UTILITIES",
                "amount": "100.00",
                "idempotency_key": "e2e-pay-1",
            },
            format="json",
        )
        assert pay.status_code == 201
        assert (
            api_client.post(
                f"/api/v1/payments/gateway/{pay.data['id']}/refund/",
                {"amount": "40.00", "reason": "Promo"},
                format="json",
            ).status_code
            == 201
        )

        # 6. Check Dashboard & AI Insights
        assert api_client.get("/api/v1/analytics/dashboard/").status_code == 200
        assert api_client.get("/api/v1/risk/ml-insights/").status_code == 200

        # 7. Verify General Ledger == Customer Subledger with 0.00 variance
        rec = ReconciliationService.run_reconciliation(notes="E2E verification")
        assert rec.status == ReconciliationStatus.MATCHED
        assert rec.variance_amount == Decimal("0.00")
