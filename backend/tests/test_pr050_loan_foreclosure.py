"""Tests for atomic loan foreclosure engine (PR 050)."""
from decimal import Decimal

import pytest
from apps.accounts_auth.models import UserRole
from apps.loans.foreclosure import foreclose_active_loan
from apps.loans.models import Loan, LoanProduct, LoanStatus
from apps.loans.services import LoanService


@pytest.mark.django_db
def test_foreclose_active_loan(customer_profile, funded_account, role_clients):
    product = LoanProduct.objects.get(code="PERSONAL")
    app = LoanService.submit_application(
        customer=customer_profile,
        product=product,
        disbursement_account=funded_account,
        requested_amount=Decimal("4000.00"),
        tenure_months=12,
        purpose="Foreclose test",
        annual_income_declared=Decimal("120000.00"),
    )
    _, employee = role_clients[UserRole.EMPLOYEE]
    LoanService.decide_and_disburse(application=app, reviewer=employee, decision="APPROVE")
    loan = Loan.objects.get(application=app)

    res = foreclose_active_loan(loan=loan, source_account=funded_account, actor=customer_profile.user)
    assert res["principal_paid"] == Decimal("4000.00")
    assert res["fee"] == Decimal("60.00")
    loan.refresh_from_db()
    assert loan.status == LoanStatus.PAID_OFF
    assert loan.outstanding_principal == Decimal("0.00")
