"""Tests for EMI Calculator, Loan Application, Disbursement, Repayment, and Overdue Penalties."""
from datetime import timedelta
from decimal import Decimal

import pytest
from apps.accounts_auth.models import UserRole
from apps.accounts_auth.services import AuthService
from apps.common.exceptions import ValidationDomainError
from apps.loans.models import (
    EMISchedule,
    EMIStatus,
    Loan,
    LoanApplicationStatus,
    LoanProduct,
    LoanStatus,
)
from apps.loans.services import LoanService, calculate_emi_schedule
from django.utils import timezone


@pytest.mark.django_db
class TestLoansAndEMICalculator:
    @pytest.mark.parametrize(
        "principal,rate,tenure",
        [
            (Decimal("10000.00"), Decimal("10.00"), 12),
            (Decimal("25000.00"), Decimal("8.50"), 24),
            (Decimal("50000.00"), Decimal("12.00"), 36),
            (Decimal("100000.00"), Decimal("6.95"), 60),
            (Decimal("12000.00"), Decimal("0.00"), 12),
            (Decimal("1500.00"), Decimal("15.00"), 6),
        ],
    )
    def test_emi_calculator_amortization_invariants(self, principal, rate, tenure):
        calc = calculate_emi_schedule(principal=principal, annual_rate=rate, tenure_months=tenure)
        assert len(calc["schedule"]) == tenure
        principal_sum = sum(row["principal_component"] for row in calc["schedule"])
        assert principal_sum == principal
        assert calc["schedule"][-1]["remaining_balance"] == Decimal("0.00")
        assert calc["total_payable"] == principal + calc["total_interest"]

    def test_emi_calculator_endpoint_allows_public_preview(self, api_client):
        res = api_client.post(
            "/api/v1/loans/emi-calculator/",
            {"principal": "30000.00", "annual_interest_rate": "9.00", "tenure_months": 36},
            format="json",
        )
        assert res.status_code == 200
        assert Decimal(res.data["monthly_emi"]) > Decimal("900.00")
        assert len(res.data["schedule"]) == 36

    def test_loan_application_disbursement_and_full_repayment(
        self, customer_profile, funded_account, role_clients
    ):
        product = LoanProduct.objects.get(code="PERSONAL")
        app = LoanService.submit_application(
            customer=customer_profile,
            product=product,
            disbursement_account=funded_account,
            requested_amount=Decimal("6000.00"),
            tenure_months=6,
            purpose="Equipment upgrade",
            annual_income_declared=Decimal("120000.00"),
            existing_monthly_debt=Decimal("200.00"),
        )
        assert app.status == LoanApplicationStatus.PENDING
        assert Decimal("0.0000") <= app.ml_eligibility_score <= Decimal("1.0000")

        _, employee = role_clients[UserRole.EMPLOYEE]
        decided = LoanService.decide_and_disburse(
            application=app, reviewer=employee, decision="APPROVE", notes="Approved"
        )
        assert decided.status == LoanApplicationStatus.DISBURSED
        funded_account.refresh_from_db()
        assert funded_account.balance == Decimal("26000.00")

        loan = Loan.objects.get(application=decided)
        assert loan.emi_schedule.count() == 6

        for _ in range(6):
            LoanService.pay_next_emi(
                loan=loan, source_account=funded_account, actor=customer_profile.user
            )
        loan.refresh_from_db()
        assert loan.status == LoanStatus.PAID_OFF
        assert loan.outstanding_principal == Decimal("0.00")

    def test_loan_rejection_does_not_disburse(self, customer_profile, funded_account, role_clients):
        product = LoanProduct.objects.get(code="PERSONAL")
        app = LoanService.submit_application(
            customer=customer_profile,
            product=product,
            disbursement_account=funded_account,
            requested_amount=Decimal("5000.00"),
            tenure_months=12,
            purpose="Test reject",
            annual_income_declared=Decimal("50000.00"),
        )
        _, employee = role_clients[UserRole.EMPLOYEE]
        decided = LoanService.decide_and_disburse(
            application=app, reviewer=employee, decision="REJECT", notes="High DTI"
        )
        assert decided.status == LoanApplicationStatus.REJECTED
        funded_account.refresh_from_db()
        assert funded_account.balance == Decimal("20000.00")

    def test_overdue_emi_penalty_task(self, customer_profile, funded_account, role_clients):
        product = LoanProduct.objects.get(code="PERSONAL")
        app = LoanService.submit_application(
            customer=customer_profile,
            product=product,
            disbursement_account=funded_account,
            requested_amount=Decimal("3000.00"),
            tenure_months=6,
            purpose="Overdue test",
            annual_income_declared=Decimal("120000.00"),
        )
        _, employee = role_clients[UserRole.EMPLOYEE]
        LoanService.decide_and_disburse(application=app, reviewer=employee, decision="APPROVE")
        emi = EMISchedule.objects.filter(loan__application=app).order_by("installment_number").first()
        emi.due_date = timezone.now().date() - timedelta(days=5)
        emi.save(update_fields=["due_date"])

        updated_count = LoanService.process_overdue_emis()
        assert updated_count >= 1
        emi.refresh_from_db()
        assert emi.status == EMIStatus.OVERDUE
        assert emi.penalty_amount > Decimal("0.00")

    def test_loan_api_apply_and_pay_emi(self, api_client, funded_account, role_clients):
        tokens = AuthService.issue_tokens(funded_account.customer.user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        product = LoanProduct.objects.get(code="PERSONAL")

        app_res = api_client.post(
            "/api/v1/loans/applications/",
            {
                "product": str(product.id),
                "disbursement_account": str(funded_account.id),
                "requested_amount": "4000.00",
                "tenure_months": 6,
                "purpose": "API Loan",
                "annual_income_declared": "100000.00",
                "existing_monthly_debt": "100.00",
            },
            format="json",
        )
        assert app_res.status_code == 201
        emp_client, _ = role_clients[UserRole.EMPLOYEE]
        dec_res = emp_client.post(
            f"/api/v1/loans/applications/{app_res.data['id']}/decide/",
            {"decision": "APPROVE", "notes": "OK"},
            format="json",
        )
        assert dec_res.status_code == 200
        assert dec_res.data["status"] == "DISBURSED"

        with pytest.raises(ValidationDomainError):
            calculate_emi_schedule(principal=Decimal("1000"), annual_rate=Decimal("-1"), tenure_months=12)
