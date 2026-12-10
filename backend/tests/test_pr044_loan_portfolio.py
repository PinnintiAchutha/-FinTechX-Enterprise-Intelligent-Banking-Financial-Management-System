"""Tests for SQL loan portfolio summary metrics (PR 044)."""
from decimal import Decimal

import pytest
from apps.loans.queries import get_loan_portfolio_summary


@pytest.mark.django_db
def test_loan_portfolio_summary():
    summary = get_loan_portfolio_summary()
    assert summary["active_loans_count"] == 0
    assert summary["total_outstanding_principal"] == Decimal("0.00")
