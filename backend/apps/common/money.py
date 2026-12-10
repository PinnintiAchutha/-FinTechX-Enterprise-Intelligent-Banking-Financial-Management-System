"""Precision monetary helpers using Decimal with banker's rounding."""
from decimal import Decimal, ROUND_HALF_UP

TWO_PLACES = Decimal("0.01")
ZERO = Decimal("0.00")


def to_decimal(value: str | int | float | Decimal) -> Decimal:
    """Convert numeric input to a 2-decimal-place Decimal safely."""
    if isinstance(value, Decimal):
        return value.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)
    return Decimal(str(value)).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def ensure_positive_amount(amount: str | int | float | Decimal, label: str = "Amount") -> Decimal:
    """Validate and return a strictly positive 2-decimal Decimal amount."""
    dec = to_decimal(amount)
    if dec <= ZERO:
        from apps.common.exceptions import ValidationDomainError

        raise ValidationDomainError(f"{label} must be greater than zero.")
    return dec


def to_minor_units(amount: str | int | float | Decimal) -> int:
    """Convert a monetary Decimal amount into integer minor units (cents)."""
    return int((to_decimal(amount) * 100).to_integral_value(rounding=ROUND_HALF_UP))


def from_minor_units(cents: int) -> Decimal:
    """Convert integer minor units (cents) back to a 2-decimal Decimal."""
    return (Decimal(cents) / Decimal(100)).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)
