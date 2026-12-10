"""Tests for safe bank account closure workflow (PR 046)."""
from decimal import Decimal

import pytest
from apps.banking.lifecycle import close_bank_account
from apps.banking.models import AccountStatus
from apps.banking.services import BankingService
from apps.common.exceptions import ValidationDomainError


@pytest.mark.django_db
def test_close_bank_account_requires_zero_balance(funded_account):
    with pytest.raises(ValidationDomainError):
        close_bank_account(account=funded_account, actor=funded_account.customer.user)

    BankingService.withdraw(account=funded_account, amount=Decimal("20000.00"))
    closed = close_bank_account(account=funded_account, actor=funded_account.customer.user)
    assert closed.status == AccountStatus.CLOSED
