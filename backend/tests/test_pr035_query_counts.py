"""Tests for N+1 query bounds and chunked queryset iteration (PR 035)."""
import pytest
from apps.accounts_auth.models import UserRole
from apps.banking.models import BankAccount
from apps.common.query_utils import chunked_queryset_iterator


@pytest.mark.django_db
def test_query_budget_on_banking_accounts(role_clients, funded_account, django_assert_num_queries):
    emp_client, _ = role_clients[UserRole.EMPLOYEE]
    with django_assert_num_queries(4, exact=False):
        res = emp_client.get("/api/v1/banking/accounts/")
        assert res.status_code == 200
    items = list(chunked_queryset_iterator(BankAccount.objects.all(), chunk_size=10))
    assert len(items) == 1
