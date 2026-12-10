"""Tests for branch target attainment calculator (PR 070)."""
import pytest
from apps.analytics.branch_kpis import compute_branch_target_attainment


@pytest.mark.django_db
def test_branch_target_attainment(funded_account):
    rows = compute_branch_target_attainment()
    assert len(rows) >= 1
    assert rows[0]["actual_deposits"] == 20000.0
    assert rows[0]["attainment_percent"] == 2.0
