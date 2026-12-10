"""Tests for monthly expense SQL rollup (PR 040)."""
from datetime import date
from decimal import Decimal

import pytest
from apps.finance.rollups import monthly_expense_rollup
from apps.finance.services import ExpenseService


@pytest.mark.django_db
def test_monthly_expense_rollup(customer_profile, funded_account):
    ExpenseService.record_expense(
        customer=customer_profile,
        account=funded_account,
        category="GROCERIES",
        merchant="Market A",
        amount=Decimal("80.00"),
        expense_date=date(2026, 11, 5),
    )
    ExpenseService.record_expense(
        customer=customer_profile,
        account=funded_account,
        category="DINING",
        merchant="Cafe B",
        amount=Decimal("20.00"),
        expense_date=date(2026, 11, 18),
    )
    rollup = monthly_expense_rollup(customer=customer_profile)
    assert len(rollup) == 1
    assert Decimal(rollup[0]["total"]) == Decimal("100.00")
