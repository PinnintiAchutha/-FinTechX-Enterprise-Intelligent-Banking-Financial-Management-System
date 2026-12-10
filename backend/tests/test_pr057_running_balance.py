"""Tests for chronological running-balance verifier (PR 057)."""
from decimal import Decimal

import pytest
from apps.banking.services import BankingService
from apps.ledger.statement_reconcile import verify_account_running_balances
from apps.transfers.services import TransferService


@pytest.mark.django_db
def test_verify_account_running_balances(funded_account, second_customer_account):
    BankingService.deposit(account=funded_account, amount=Decimal("1000.00"))
    BankingService.withdraw(account=funded_account, amount=Decimal("300.00"))
    TransferService.execute_transfer(
        source_account=funded_account,
        destination_account_number=second_customer_account.account_number,
        amount=Decimal("200.00"),
        actor=funded_account.customer.user,
    )
    res = verify_account_running_balances(funded_account)
    assert res["is_consistent"] is True
    assert res["computed_balance"] == Decimal("20500.00")
