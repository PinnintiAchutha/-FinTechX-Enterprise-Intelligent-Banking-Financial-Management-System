"""Tests for premature Fixed Deposit closure with penalty (PR 047)."""
from decimal import Decimal

import pytest
from apps.banking.fd_early_close import close_fixed_deposit_early
from apps.banking.models import AccountStatus
from apps.banking.services import BankingService


@pytest.mark.django_db
def test_fd_early_closure(customer_profile, funded_account):
    fd = BankingService.open_fixed_deposit(
        customer=customer_profile,
        source_account=funded_account,
        principal_amount=Decimal("2000.00"),
        tenure_months=12,
    )
    res = close_fixed_deposit_early(fd_account=fd)
    assert res["penalty"] == Decimal("20.00")
    assert res["payout"] == Decimal("1980.00")
    fd.refresh_from_db()
    funded_account.refresh_from_db()
    assert fd.status == AccountStatus.CLOSED
    assert funded_account.balance == Decimal("19980.00")
