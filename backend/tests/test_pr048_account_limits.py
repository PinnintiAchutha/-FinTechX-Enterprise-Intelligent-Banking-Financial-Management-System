"""Tests for account daily transfer and overdraft limit policy (PR 048)."""
from decimal import Decimal

import pytest
from apps.accounts_auth.models import UserRole
from apps.banking.limits import update_account_limits
from apps.common.exceptions import ValidationDomainError


@pytest.mark.django_db
def test_account_limits_policy(funded_account, role_clients):
    updated = update_account_limits(
        account=funded_account,
        actor=funded_account.customer.user,
        daily_transfer_limit=Decimal("30000.00"),
    )
    assert updated.daily_transfer_limit == Decimal("30000.00")

    with pytest.raises(ValidationDomainError):
        update_account_limits(
            account=funded_account,
            actor=funded_account.customer.user,
            overdraft_limit=Decimal("1000.00"),
        )

    _, employee = role_clients[UserRole.EMPLOYEE]
    staff_upd = update_account_limits(
        account=funded_account, actor=employee, overdraft_limit=Decimal("2500.00")
    )
    assert staff_upd.overdraft_limit == Decimal("2500.00")
