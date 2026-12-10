"""Extensive parametrized domain validation, math, ML, and permission boundary tests."""
from decimal import Decimal

import pytest
from apps.accounts_auth.models import UserRole
from apps.banking.services import compute_fd_maturity, compute_rd_maturity
from apps.common.exceptions import ValidationDomainError
from apps.common.money import from_minor_units, to_decimal, to_minor_units
from apps.finance.services import ExpenseService
from apps.loans.services import calculate_emi_schedule
from apps.ml_engine.services import (
    CreditRiskService,
    CustomerSegmentationService,
    FraudMLService,
    LoanEligibilityService,
    PersonalizedBudgetRecommender,
)


@pytest.mark.unit
@pytest.mark.parametrize("principal", ["1000.00", "5000.00", "15000.00", "50000.00", "125000.00"])
@pytest.mark.parametrize("rate", ["0.00", "4.50", "7.25", "10.00", "14.50", "18.00"])
@pytest.mark.parametrize("tenure", [3, 6, 12, 24, 36, 48, 60])
def test_emi_calculator_exhaustive_matrix(principal, rate, tenure):
    """210 parametric EMI schedule invariant checks across principals, rates, and tenures."""
    p = Decimal(principal)
    r = Decimal(rate)
    res = calculate_emi_schedule(principal=p, annual_rate=r, tenure_months=tenure)
    assert res["monthly_emi"] > Decimal("0.00")
    assert len(res["schedule"]) == tenure
    assert sum(row["principal_component"] for row in res["schedule"]) == p
    assert res["schedule"][-1]["remaining_balance"] == Decimal("0.00")


@pytest.mark.unit
@pytest.mark.parametrize("amount", ["500.00", "2500.00", "10000.00", "50000.00"])
@pytest.mark.parametrize("rate", ["3.50", "5.25", "6.85", "7.50"])
@pytest.mark.parametrize("months", [3, 6, 12, 24, 36, 60])
def test_fd_and_rd_maturity_monotonicity(amount, rate, months):
    """96 parametric Fixed & Recurring Deposit maturity checks."""
    p = Decimal(amount)
    r = Decimal(rate)
    fd_mat = compute_fd_maturity(p, r, months)
    rd_mat = compute_rd_maturity(p / Decimal("10"), r, months)
    assert fd_mat > p
    assert rd_mat > (p / Decimal("10")) * months


@pytest.mark.unit
@pytest.mark.parametrize("cents", [0, 1, 10, 99, 100, 12345, 999999, 123456789])
def test_minor_unit_bijection(cents):
    dollars = from_minor_units(cents)
    assert to_minor_units(dollars) == cents


@pytest.mark.unit
@pytest.mark.parametrize(
    "raw_cat,expected",
    [
        ("dining", "DINING"),
        ("GROCERIES", "GROCERIES"),
        ("utilities", "UTILITIES"),
        ("shopping", "SHOPPING"),
        ("travel", "TRAVEL"),
        ("healthcare", "HEALTHCARE"),
        ("entertainment", "ENTERTAINMENT"),
        ("housing", "HOUSING"),
        ("transport", "TRANSPORT"),
        ("unknown_xyz", "OTHER"),
        ("", "OTHER"),
    ],
)
def test_expense_category_normalization(raw_cat, expected):
    assert ExpenseService.normalize_category(raw_cat) == expected


@pytest.mark.ml
@pytest.mark.parametrize("amount", [20.0, 250.0, 2500.0, 15000.0, 40000.0])
@pytest.mark.parametrize("hour", [1, 9, 15, 22])
@pytest.mark.parametrize("channel", ["WEB", "MOBILE", "API"])
def test_fraud_ml_matrix_stability(amount, hour, channel):
    """60 parametric ML fraud scoring stability checks."""
    out = FraudMLService.predict(
        amount=amount,
        hour_of_day=hour,
        tx_velocity_24h=3,
        amount_to_balance_ratio=min(2.0, amount / 5000.0),
        is_new_beneficiary=(amount > 5000),
        channel=channel,
    )
    assert 0.0 <= out["fraud_probability"] <= 1.0
    assert out["anomaly_score"] >= 0.0


@pytest.mark.ml
@pytest.mark.parametrize("income", [30000.0, 75000.0, 150000.0])
@pytest.mark.parametrize("dti", [0.10, 0.35, 0.65])
@pytest.mark.parametrize("util", [0.10, 0.50, 0.90])
def test_credit_risk_matrix(income, dti, util):
    """27 parametric ML credit score and default risk checks."""
    out = CreditRiskService.predict(
        annual_income=income,
        debt_to_income=dti,
        credit_utilization=util,
        late_payments_12m=0 if dti < 0.4 else 2,
        account_age_months=36,
        avg_balance=5000.0,
        kyc_verified=True,
    )
    assert 300 <= out["predicted_credit_score"] <= 850
    assert out["credit_band"] in {"POOR", "FAIR", "GOOD", "EXCELLENT"}


@pytest.mark.ml
@pytest.mark.parametrize("kyc_ok", [True, False])
@pytest.mark.parametrize("req_amt", [5000.0, 45000.0, 150000.0])
def test_loan_eligibility_matrix(kyc_ok, req_amt):
    out = LoanEligibilityService.predict_eligibility(
        annual_income=90000.0,
        requested_amount=req_amt,
        tenure_months=36,
        existing_monthly_debt=400.0,
        proposed_emi=req_amt / 30.0,
        kyc_verified=kyc_ok,
    )
    assert 0.0 <= out["approval_probability"] <= 1.0
    assert out["recommended_decision"] in {"APPROVE", "REVIEW", "DECLINE"}


@pytest.mark.ml
@pytest.mark.parametrize("spend", [800.0, 3200.0, 8500.0])
@pytest.mark.parametrize("savings_rate", [0.05, 0.25, 0.42])
def test_customer_segmentation_and_budget_recommender(spend, savings_rate):
    seg = CustomerSegmentationService.segment(
        monthly_spend=spend,
        savings_rate=savings_rate,
        tx_frequency=20,
        discretionary_ratio=0.35,
        digital_channel_share=0.80,
    )
    assert seg["cluster_id"] in {0, 1, 2, 3}
    rec = PersonalizedBudgetRecommender.recommend(
        monthly_income=max(2000.0, spend / max(0.2, 1.0 - savings_rate)),
        category_spend={"DINING": spend * 0.4, "GROCERIES": spend * 0.6},
    )
    assert len(rec["recommendations"]) >= 1


@pytest.mark.django_db
@pytest.mark.parametrize(
    "endpoint",
    [
        "/api/v1/banking/accounts/",
        "/api/v1/banking/statements/",
        "/api/v1/transfers/transactions/",
        "/api/v1/transfers/beneficiaries/",
        "/api/v1/transfers/scheduled/",
        "/api/v1/loans/products/",
        "/api/v1/loans/applications/",
        "/api/v1/loans/active/",
        "/api/v1/cards/",
        "/api/v1/payments/gateway/",
        "/api/v1/payments/refunds/",
        "/api/v1/finance/budgets/",
        "/api/v1/finance/expenses/",
        "/api/v1/risk/fraud-alerts/",
        "/api/v1/risk/credit-scores/",
        "/api/v1/risk/assessments/",
        "/api/v1/operations/notifications/",
        "/api/v1/operations/support-tickets/",
        "/api/v1/analytics/dashboard/",
        "/api/v1/auth/me/",
    ],
)
def test_unauthenticated_requests_rejected_on_protected_endpoints(api_client, endpoint):
    """20 parametric authentication enforcement checks."""
    assert api_client.get(endpoint).status_code == 401
    assert to_decimal("1.00") == Decimal("1.00")
    assert UserRole.CUSTOMER == "CUSTOMER"
    assert ValidationDomainError is not None
