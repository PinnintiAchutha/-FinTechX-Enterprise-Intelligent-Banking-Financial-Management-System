"""Tests for centralized queryset customer/staff isolation helper (PR 026)."""
import pytest
from apps.accounts_auth.models import UserRole
from apps.accounts_auth.scope_guards import scope_queryset_to_user
from apps.banking.models import BankAccount


@pytest.mark.django_db
def test_scope_queryset_to_user(funded_account, second_customer_account, role_clients):
    qs = BankAccount.objects.all()
    cust_qs = scope_queryset_to_user(qs, funded_account.customer.user)
    assert cust_qs.count() == 1
    assert cust_qs.first().id == funded_account.id

    _, employee = role_clients[UserRole.EMPLOYEE]
    staff_qs = scope_queryset_to_user(qs, employee)
    assert staff_qs.count() == 2
