"""Tests for branch KPI SQL rollup query (PR 041)."""
from decimal import Decimal

import pytest
from apps.organization.rollups import aggregate_branch_kpis


@pytest.mark.django_db
def test_aggregate_branch_kpis(funded_account):
    kpis = aggregate_branch_kpis()
    assert len(kpis) >= 1
    assert Decimal(kpis[0]["deposits_total"]) == Decimal("20000.00")
