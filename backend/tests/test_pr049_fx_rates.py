"""Tests for simulated FX currency conversion (PR 049)."""
from decimal import Decimal

import pytest
from apps.banking.fx_rates import convert_currency
from apps.common.exceptions import ValidationDomainError


def test_simulated_fx_converter():
    res = convert_currency(amount=Decimal("100.00"), from_currency="USD", to_currency="EUR")
    assert res["converted_amount"] == Decimal("92.00")

    same = convert_currency(amount=Decimal("50.00"), from_currency="GBP", to_currency="GBP")
    assert same["converted_amount"] == Decimal("50.00")

    with pytest.raises(ValidationDomainError):
        convert_currency(amount=Decimal("10.00"), from_currency="USD", to_currency="XYZ")
