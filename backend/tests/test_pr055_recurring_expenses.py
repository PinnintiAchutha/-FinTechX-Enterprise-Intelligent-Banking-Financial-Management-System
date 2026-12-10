"""Tests for recurring expense & subscription merchant detector (PR 055)."""
from decimal import Decimal

import pytest
from apps.finance.recurring import detect_recurring_merchants
from apps.finance.services import ExpenseService


@pytest.mark.django_db
def test_detect_recurring_merchants(customer_profile, funded_account):
    for _ in range(3):
        ExpenseService.record_expense(
            customer=customer_profile,
            account=funded_account,
            category="ENTERTAINMENT",
            merchant="StreamCloud",
            amount=Decimal("15.99"),
        )
    ExpenseService.record_expense(
        customer=customer_profile,
        account=funded_account,
        category="DINING",
        merchant="OneTimeCafe",
        amount=Decimal("12.00"),
    )
    recurring = detect_recurring_merchants(customer=customer_profile)
    assert len(recurring) == 1
    assert recurring[0]["merchant"] == "StreamCloud"
    assert recurring[0]["occurrences"] == 3
