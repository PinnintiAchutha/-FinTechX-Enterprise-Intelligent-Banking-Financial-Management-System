"""Projected batch interest preview helpers using queryset.only()."""
from decimal import Decimal

from apps.banking.models import AccountStatus, BankAccount
from apps.common.money import ZERO, to_decimal


def preview_daily_interest_total() -> Decimal:
    """Compute projected daily interest across active accounts using minimal column projection."""
    total = ZERO
    qs = (
        BankAccount.objects.filter(
            status=AccountStatus.ACTIVE,
            balance__gt=ZERO,
            interest_rate__gt=ZERO,
        )
        .only("id", "balance", "interest_rate")
        .iterator(chunk_size=200)
    )
    for acc in qs:
        daily_rate = (acc.interest_rate / Decimal("100")) / Decimal("365")
        total += to_decimal(acc.balance * daily_rate)
    return to_decimal(total)
