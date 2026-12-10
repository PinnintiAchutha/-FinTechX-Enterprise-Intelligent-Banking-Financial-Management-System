"""Account daily transfer and overdraft limit update policy helpers."""
from decimal import Decimal

from apps.accounts_auth.models import UserRole
from apps.banking.models import AccountType, BankAccount
from apps.common.exceptions import ValidationDomainError
from apps.common.money import ZERO, to_decimal

MAX_DAILY_LIMIT_BY_TYPE = {
    AccountType.SAVINGS: Decimal("50000.00"),
    AccountType.CURRENT: Decimal("500000.00"),
}


def update_account_limits(
    *,
    account: BankAccount,
    actor,
    daily_transfer_limit: Decimal | None = None,
    overdraft_limit: Decimal | None = None,
) -> BankAccount:
    """Enforce role and product bounds when updating transfer or overdraft limits."""
    if daily_transfer_limit is not None:
        cap = MAX_DAILY_LIMIT_BY_TYPE.get(account.account_type, ZERO)
        dl = to_decimal(daily_transfer_limit)
        if dl < ZERO or dl > cap:
            raise ValidationDomainError(f"Daily transfer limit must be between $0 and ${cap}.")
        account.daily_transfer_limit = dl

    if overdraft_limit is not None:
        if actor.role == UserRole.CUSTOMER:
            raise ValidationDomainError("Only bank staff can modify overdraft limits.")
        od = to_decimal(overdraft_limit)
        if od < ZERO or od > Decimal("50000.00"):
            raise ValidationDomainError("Overdraft limit must be between $0 and $50,000.00.")
        account.overdraft_limit = od

    account.save(update_fields=["daily_transfer_limit", "overdraft_limit", "updated_at"])
    return account
