"""Tests for financial savings goal projection calculator (PR 054)."""
from decimal import Decimal

from apps.finance.goals import compute_goal_projection


def test_compute_goal_projection():
    proj = compute_goal_projection(
        target_amount=Decimal("10000.00"),
        current_saved=Decimal("2500.00"),
        monthly_contribution=Decimal("500.00"),
    )
    assert proj["remaining_amount"] == Decimal("7500.00")
    assert proj["progress_percent"] == 25.0
    assert proj["estimated_months_remaining"] == 15
