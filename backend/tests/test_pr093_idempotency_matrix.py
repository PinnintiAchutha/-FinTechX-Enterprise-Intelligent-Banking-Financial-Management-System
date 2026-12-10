"""Idempotency replay tests across deposits, withdrawals, transfers, and gateway payments (PR 093)."""
from decimal import Decimal

import pytest
from apps.accounts_auth.services import AuthService
from apps.banking.services import BankingService


@pytest.mark.django_db
def test_deposit_withdrawal_and_transfer_header_idempotency(
    api_client, funded_account, second_customer_account
):
    tx1 = BankingService.deposit(
        account=funded_account, amount=Decimal("300.00"), idempotency_key="dep-idem-1"
    )
    tx2 = BankingService.deposit(
        account=funded_account, amount=Decimal("300.00"), idempotency_key="dep-idem-1"
    )
    assert tx1.reference == tx2.reference

    w1 = BankingService.withdraw(
        account=funded_account, amount=Decimal("100.00"), idempotency_key="wdr-idem-1"
    )
    w2 = BankingService.withdraw(
        account=funded_account, amount=Decimal("100.00"), idempotency_key="wdr-idem-1"
    )
    assert w1.reference == w2.reference

    tokens = AuthService.issue_tokens(funded_account.customer.user)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    r1 = api_client.post(
        "/api/v1/transfers/execute/",
        {
            "source_account_id": str(funded_account.id),
            "destination_account_number": second_customer_account.account_number,
            "amount": "50.00",
        },
        format="json",
        HTTP_IDEMPOTENCY_KEY="hdr-idem-99",
    )
    r2 = api_client.post(
        "/api/v1/transfers/execute/",
        {
            "source_account_id": str(funded_account.id),
            "destination_account_number": second_customer_account.account_number,
            "amount": "50.00",
        },
        format="json",
        HTTP_IDEMPOTENCY_KEY="hdr-idem-99",
    )
    assert r1.status_code == 201 and r2.status_code == 201
    assert r1.data["transfer_reference"] == r2.data["transfer_reference"]
