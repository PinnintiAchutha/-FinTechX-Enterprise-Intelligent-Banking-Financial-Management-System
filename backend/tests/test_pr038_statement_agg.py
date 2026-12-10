"""Tests for SQL statement aggregation helper (PR 038)."""
from datetime import timedelta
from decimal import Decimal

import pytest
from apps.banking.aggregations import aggregate_statement_totals
from apps.banking.services import BankingService
from django.utils import timezone


@pytest.mark.django_db
def test_sql_statement_aggregation(funded_account):
    BankingService.withdraw(account=funded_account, amount=Decimal("500.00"))
    today = timezone.now().date()
    agg = aggregate_statement_totals(
        account=funded_account, period_start=today - timedelta(days=1), period_end=today
    )
    assert agg["total_credits"] == Decimal("20000.00")
    assert agg["total_debits"] == Decimal("500.00")
    assert agg["transaction_count"] == 2
