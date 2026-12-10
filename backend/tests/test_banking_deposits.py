"""Tests for Savings, Current, Fixed Deposit, Recurring Deposit, Interest, and PDF Statements."""
from datetime import timedelta
from decimal import Decimal

import pytest
from apps.accounts_auth.models import UserRole
from apps.accounts_auth.services import AuthService
from apps.banking.models import AccountStatus, AccountType
from apps.banking.services import BankingService, compute_fd_maturity, compute_rd_maturity
from apps.common.exceptions import AccountFrozenError, InsufficientFundsError, ValidationDomainError
from django.utils import timezone


@pytest.mark.django_db
class TestBankingAccountsAndDeposits:
    @pytest.mark.parametrize("acc_type", [AccountType.SAVINGS, AccountType.CURRENT])
    def test_open_account_and_deposit_withdraw(self, customer_profile, acc_type):
        acc = BankingService.open_account(
            customer=customer_profile,
            account_type=acc_type,
            initial_deposit=Decimal("1000.00"),
            actor=customer_profile.user,
        )
        assert acc.balance == Decimal("1000.00")

        BankingService.deposit(account=acc, amount=Decimal("500.25"), actor=customer_profile.user)
        acc.refresh_from_db()
        assert acc.balance == Decimal("1500.25")

        BankingService.withdraw(account=acc, amount=Decimal("200.25"), actor=customer_profile.user)
        acc.refresh_from_db()
        assert acc.balance == Decimal("1300.00")

    def test_withdraw_insufficient_funds_rejected(self, funded_account):
        with pytest.raises(InsufficientFundsError):
            BankingService.withdraw(account=funded_account, amount=Decimal("50000.00"))

    def test_frozen_account_blocks_deposit_and_withdraw(self, funded_account):
        BankingService.set_account_status(
            account=funded_account, status=AccountStatus.FROZEN, reason="Compliance check"
        )
        with pytest.raises(AccountFrozenError):
            BankingService.deposit(account=funded_account, amount=Decimal("100.00"))
        with pytest.raises(AccountFrozenError):
            BankingService.withdraw(account=funded_account, amount=Decimal("100.00"))

    @pytest.mark.parametrize("tenure", [3, 6, 12, 24, 36, 60])
    def test_fixed_deposit_booking_and_maturity_math(self, customer_profile, funded_account, tenure):
        fd = BankingService.open_fixed_deposit(
            customer=customer_profile,
            source_account=funded_account,
            principal_amount=Decimal("2000.00"),
            tenure_months=tenure,
        )
        assert fd.account_type == AccountType.FIXED_DEPOSIT
        assert fd.balance == Decimal("2000.00")
        assert fd.fixed_deposit_detail.maturity_amount > Decimal("2000.00")
        expected = compute_fd_maturity(
            Decimal("2000.00"), fd.fixed_deposit_detail.annual_interest_rate, tenure
        )
        assert fd.fixed_deposit_detail.maturity_amount == expected

    def test_fd_invalid_tenure_rejected(self, customer_profile, funded_account):
        with pytest.raises(ValidationDomainError):
            BankingService.open_fixed_deposit(
                customer=customer_profile,
                source_account=funded_account,
                principal_amount=Decimal("1000.00"),
                tenure_months=1,
            )

    @pytest.mark.parametrize("tenure", [6, 12, 24])
    def test_recurring_deposit_booking_and_installment(self, customer_profile, funded_account, tenure):
        rd = BankingService.open_recurring_deposit(
            customer=customer_profile,
            source_account=funded_account,
            monthly_installment=Decimal("300.00"),
            tenure_months=tenure,
        )
        assert rd.balance == Decimal("300.00")
        detail = BankingService.pay_rd_installment(rd_account=rd)
        assert detail.installments_paid == 2
        rd.refresh_from_db()
        assert rd.balance == Decimal("600.00")
        assert compute_rd_maturity(Decimal("300.00"), detail.annual_interest_rate, tenure) > Decimal(
            300 * tenure
        )

    def test_daily_interest_accrual_credits_balance(self, funded_account):
        before = funded_account.balance
        count = BankingService.accrue_daily_interest()
        assert count >= 1
        funded_account.refresh_from_db()
        assert funded_account.balance > before

    def test_statement_generation_and_pdf_export(self, api_client, funded_account):
        today = timezone.now().date()
        stmt = BankingService.generate_statement(
            account=funded_account,
            period_start=today - timedelta(days=30),
            period_end=today,
        )
        assert stmt.closing_balance == funded_account.balance
        pdf_bytes = BankingService.render_statement_pdf(stmt)
        assert pdf_bytes.startswith(b"%PDF-")

        tokens = AuthService.issue_tokens(funded_account.customer.user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        res = api_client.get(f"/api/v1/banking/statements/{stmt.id}/pdf/")
        assert res.status_code == 200
        assert res["Content-Type"] == "application/pdf"

    def test_banking_api_open_freeze_unfreeze(self, api_client, role_clients, funded_account):
        cust_tokens = AuthService.issue_tokens(funded_account.customer.user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {cust_tokens['access']}")
        res = api_client.post(
            "/api/v1/banking/accounts/",
            {"account_type": "CURRENT", "initial_deposit": "500.00", "nickname": "API Checking"},
            format="json",
        )
        assert res.status_code == 201
        acc_id = res.data["id"]

        emp_client, _ = role_clients[UserRole.EMPLOYEE]
        assert emp_client.post(f"/api/v1/banking/accounts/{acc_id}/freeze/", {"reason": "Audit"}, format="json").status_code == 200
        assert emp_client.post(f"/api/v1/banking/accounts/{acc_id}/unfreeze/", {}, format="json").status_code == 200
