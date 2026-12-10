"""Loan partial prepayment simulator showing tenure reduction and interest savings."""
from decimal import Decimal

from apps.common.exceptions import ValidationDomainError
from apps.common.money import ensure_positive_amount, to_decimal
from apps.loans.services import calculate_emi_schedule


def simulate_partial_prepayment(
    *,
    principal: Decimal,
    annual_rate: Decimal,
    tenure_months: int,
    lump_sum_prepayment: Decimal,
) -> dict:
    """Compare baseline schedule against reduced-principal prepayment schedule."""
    p = ensure_positive_amount(principal, "Principal")
    lump = ensure_positive_amount(lump_sum_prepayment, "Prepayment")
    if lump >= p:
        raise ValidationDomainError("Partial prepayment must be less than outstanding principal.")

    baseline = calculate_emi_schedule(principal=p, annual_rate=annual_rate, tenure_months=tenure_months)
    reduced_p = to_decimal(p - lump)
    monthly_rate = (to_decimal(annual_rate) / Decimal("100")) / Decimal("12")
    emi = baseline["monthly_emi"]

    balance = reduced_p
    months_taken = 0
    new_interest = Decimal("0.00")
    while balance > Decimal("0.00") and months_taken < tenure_months:
        interest = to_decimal(balance * monthly_rate)
        principal_paid = min(balance, to_decimal(emi - interest))
        if principal_paid <= Decimal("0.00"):
            break
        balance = to_decimal(balance - principal_paid)
        new_interest += interest
        months_taken += 1

    return {
        "baseline_total_interest": baseline["total_interest"],
        "new_total_interest": to_decimal(new_interest),
        "interest_saved": to_decimal(max(Decimal("0.00"), baseline["total_interest"] - new_interest)),
        "months_saved": max(0, tenure_months - months_taken),
    }
