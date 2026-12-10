"""Tests for loan partial prepayment savings simulator (PR 051)."""
from decimal import Decimal

from apps.loans.prepayment import simulate_partial_prepayment


def test_loan_partial_prepayment_simulator():
    sim = simulate_partial_prepayment(
        principal=Decimal("20000.00"),
        annual_rate=Decimal("10.00"),
        tenure_months=36,
        lump_sum_prepayment=Decimal("5000.00"),
    )
    assert sim["interest_saved"] > Decimal("0.00")
    assert sim["months_saved"] > 0
