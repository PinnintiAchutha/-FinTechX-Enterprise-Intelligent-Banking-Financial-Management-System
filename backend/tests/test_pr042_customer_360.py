"""Tests for Customer 360 prefetched snapshot query (PR 042)."""
import pytest
from apps.customers.queries import get_customer_360_snapshot


@pytest.mark.django_db
def test_customer_360_snapshot(funded_account, django_assert_num_queries):
    with django_assert_num_queries(5, exact=False):
        snap = get_customer_360_snapshot(customer_id=str(funded_account.customer_id))
    assert snap["customer_number"] == funded_account.customer.customer_number
    assert snap["accounts_count"] == 1
