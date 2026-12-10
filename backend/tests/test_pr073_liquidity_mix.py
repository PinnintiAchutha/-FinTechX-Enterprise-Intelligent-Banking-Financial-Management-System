"""Tests for deposit mix analytics by account type (PR 073)."""
import pytest
from apps.analytics.liquidity import compute_deposit_mix_by_account_type


@pytest.mark.django_db
def test_deposit_mix_by_account_type(funded_account, second_customer_account):
    mix = compute_deposit_mix_by_account_type()
    by_type = {row["account_type"]: row for row in mix}
    assert by_type["SAVINGS"]["total_balance"] == 20000.0
    assert by_type["CURRENT"]["total_balance"] == 5000.0
