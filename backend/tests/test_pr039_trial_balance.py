"""Tests for SQL trial balance calculator (PR 039)."""
from decimal import Decimal

import pytest
from apps.ledger.trial_balance import compute_trial_balance_sql


@pytest.mark.django_db
def test_compute_trial_balance_sql(funded_account):
    tb = compute_trial_balance_sql()
    assert tb["is_balanced"] is True
    assert tb["variance"] == Decimal("0.00")
    assert tb["total_debits"] == Decimal("20000.00")
