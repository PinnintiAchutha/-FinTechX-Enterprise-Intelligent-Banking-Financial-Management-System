"""Simulated multi-currency FX rate reference table and Decimal converter."""
from decimal import Decimal

from apps.common.exceptions import ValidationDomainError
from apps.common.money import ensure_positive_amount, to_decimal

# Simulated rates relative to 1 USD (no external FX APIs)
SIMULATED_USD_RATES = {
    "USD": Decimal("1.0000"),
    "EUR": Decimal("0.9200"),
    "GBP": Decimal("0.7900"),
    "INR": Decimal("84.5000"),
    "CAD": Decimal("1.3900"),
    "JPY": Decimal("152.0000"),
}


def convert_currency(*, amount: Decimal | str, from_currency: str, to_currency: str) -> dict:
    """Convert simulated monetary amounts between supported ISO currencies."""
    amt = ensure_positive_amount(amount, "FX amount")
    src = (from_currency or "").upper()
    dst = (to_currency or "").upper()
    if src not in SIMULATED_USD_RATES or dst not in SIMULATED_USD_RATES:
        raise ValidationDomainError(f"Unsupported currency pair: {src}/{dst}")
    usd_equiv = amt / SIMULATED_USD_RATES[src]
    converted = to_decimal(usd_equiv * SIMULATED_USD_RATES[dst])
    rate = (SIMULATED_USD_RATES[dst] / SIMULATED_USD_RATES[src]).quantize(Decimal("0.0001"))
    return {
        "from_currency": src,
        "to_currency": dst,
        "original_amount": amt,
        "converted_amount": converted,
        "simulated_rate": rate,
    }
