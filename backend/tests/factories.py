"""Factory Boy factories for FinTechX automated tests."""
import secrets
from decimal import Decimal

import factory
from apps.accounts_auth.models import User, UserRole
from apps.banking.models import AccountType, BankAccount
from apps.customers.models import Customer, KYCStatus
from apps.loans.models import LoanProduct
from apps.organization.models import Branch, Employee


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    email = factory.Sequence(lambda n: f"user{n}@fintechx.test")
    username = factory.Sequence(lambda n: f"user_{n}")
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    role = UserRole.CUSTOMER
    is_active = True

    @factory.post_generation
    def password(self, create, extracted, **kwargs):
        pwd = extracted or "TestPass@2026!"
        self.set_password(pwd)
        if create:
            self.save(update_fields=["password"])


class BranchFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Branch

    code = factory.Sequence(lambda n: f"BR-{100 + n}")
    name = factory.Sequence(lambda n: f"Branch {n}")
    city = "New York"
    state = "NY"
    address = "100 Wall Street"
    ifsc_or_routing = factory.Sequence(lambda n: f"FXUS00{100 + n}")


class EmployeeFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Employee

    user = factory.SubFactory(UserFactory, role=UserRole.EMPLOYEE)
    employee_code = factory.Sequence(lambda n: f"EMP-{1000 + n}")
    branch = factory.SubFactory(BranchFactory)
    department = "Retail Banking"
    designation = "Officer"


class CustomerFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Customer

    user = factory.SubFactory(UserFactory, role=UserRole.CUSTOMER)
    customer_number = factory.Sequence(lambda n: f"CUS-{100000 + n}")
    branch = factory.SubFactory(BranchFactory)
    annual_income = Decimal("95000.00")
    kyc_status = KYCStatus.VERIFIED


class BankAccountFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = BankAccount

    customer = factory.SubFactory(CustomerFactory)
    branch = factory.LazyAttribute(lambda o: o.customer.branch)
    account_number = factory.Sequence(
        lambda n: f"FX10{n:06d}{secrets.randbelow(9000) + 1000}"
    )
    account_type = AccountType.SAVINGS
    nickname = "Primary Savings"
    balance = Decimal("0.00")
    interest_rate = Decimal("3.75")
    daily_transfer_limit = Decimal("25000.00")


class LoanProductFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = LoanProduct

    code = factory.Sequence(lambda n: f"LP{n:03d}")
    name = factory.Sequence(lambda n: f"Personal Loan {n}")
    min_amount = Decimal("500.00")
    max_amount = Decimal("200000.00")
    min_tenure_months = 3
    max_tenure_months = 120
    annual_interest_rate = Decimal("10.00")
