"""Tests for projected batch interest preview (PR 037)."""
from decimal import Decimal

import pytest
from apps.banking.batch_ops import preview_daily_interest_total


@pytest.mark.django_db
def test_preview_daily_interest_total(funded_account):
    projected = preview_daily_interest_total()
    assert projected > Decimal("0.00")
