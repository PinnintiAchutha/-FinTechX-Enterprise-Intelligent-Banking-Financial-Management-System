"""Validation helpers for monthly budgets and alert thresholds."""
from decimal import Decimal

from apps.common.exceptions import ValidationDomainError
from apps.common.money import ZERO, to_decimal


def validate_budget_parameters(
    *, month: int, year: int, limit_amount: Decimal | str, alert_threshold_percent: int
) -> tuple[int, int, Decimal, int]:
    """Validate budget period, positive cap, and alert threshold bounds."""
    if not (1 <= month <= 12):
        raise ValidationDomainError("Budget month must be between 1 and 12.")
    if not (2020 <= year <= 2100):
        raise ValidationDomainError("Budget year must be between 2020 and 2100.")
    limit = to_decimal(limit_amount)
    if limit <= ZERO:
        raise ValidationDomainError("Budget limit must be greater than zero.")
    if not (10 <= alert_threshold_percent <= 100):
        raise ValidationDomainError("Alert threshold must be between 10% and 100%.")
    return month, year, limit, alert_threshold_percent
