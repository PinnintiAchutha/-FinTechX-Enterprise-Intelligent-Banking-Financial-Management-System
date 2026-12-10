"""Tests for customer daily inflow/outflow/net cashflow series (PR 068)."""
from decimal import Decimal

import pytest
from apps.analytics.cashflow_series import compute_customer_net_cashflow_series
from apps.banking.services import BankingService


@pytest.mark.django_db
def test_customer_net_cashflow_series(funded_account):
    BankingService.withdraw(account=funded_account, amount=Decimal("2500.00"))
    series = compute_customer_net_cashflow_series(customer=funded_account.customer, days=7)
    assert len(series) == 1
    assert series[0]["inflow"] == 20000.0
    assert series[0]["outflow"] == 2500.0
    assert series[0]["net"] == 17500.0
