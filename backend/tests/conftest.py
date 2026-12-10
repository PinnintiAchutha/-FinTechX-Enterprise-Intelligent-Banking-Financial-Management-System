"""Shared Pytest fixtures for FinTechX backend test suite."""
from decimal import Decimal

import pytest
from apps.accounts_auth.models import UserRole
from apps.accounts_auth.services import AuthService
from apps.banking.services import BankingService
from apps.ledger.services import LedgerService
from apps.loans.services import LoanService
from rest_framework.test import APIClient

from .factories import BranchFactory, CustomerFactory, UserFactory


@pytest.fixture(autouse=True)
def _seed_system_defaults(db):
    LedgerService.ensure_chart_of_accounts()
    LoanService.ensure_default_products()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def branch(db):
    return BranchFactory()


@pytest.fixture
def customer_user(db):
    return UserFactory(email="cust1@fintechx.test", username="cust1", role=UserRole.CUSTOMER)


@pytest.fixture
def customer_profile(customer_user, branch):
    from apps.customers.services import CustomerService

    profile = CustomerService.ensure_profile_for_user(user=customer_user, branch=branch)
    profile.kyc_status = "VERIFIED"
    profile.annual_income = Decimal("120000.00")
    profile.save()
    return profile


@pytest.fixture
def funded_account(customer_profile):
    return BankingService.open_account(
        customer=customer_profile,
        account_type="SAVINGS",
        initial_deposit=Decimal("20000.00"),
        nickname="Test Funded Savings",
        actor=customer_profile.user,
    )


@pytest.fixture
def second_customer_account(branch):
    other = CustomerFactory(branch=branch)
    return BankingService.open_account(
        customer=other,
        account_type="CURRENT",
        initial_deposit=Decimal("5000.00"),
        nickname="Recipient Checking",
        actor=other.user,
    )


@pytest.fixture
def role_clients(db):
    """Returns authenticated APIClients for all 5 banking roles."""
    clients = {}
    for role in [
        UserRole.CUSTOMER,
        UserRole.EMPLOYEE,
        UserRole.BRANCH_MANAGER,
        UserRole.RISK_ANALYST,
        UserRole.ADMIN,
    ]:
        user = UserFactory(
            email=f"{role.lower()}@role.test",
            username=f"role_{role.lower()}",
            role=role,
            is_staff=(role == UserRole.ADMIN),
        )
        tokens = AuthService.issue_tokens(user)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        clients[role] = (client, user)
    return clients
