"""Tests for deterministic loan underwriting rules (PR 009)."""
from decimal import Decimal

from apps.loans.underwriting import evaluate_underwriting_policy


def test_underwriting_policy_approve_and_reject():
    ok = evaluate_underwriting_policy(
        annual_income=Decimal("120000.00"),
        requested_amount=Decimal("20000.00"),
        existing_monthly_debt=Decimal("500.00"),
        proposed_emi=Decimal("650.00"),
        kyc_verified=True,
    )
    assert ok.eligible is True
    assert ok.reasons == []

    bad = evaluate_underwriting_policy(
        annual_income=Decimal("36000.00"),
        requested_amount=Decimal("200000.00"),
        existing_monthly_debt=Decimal("1500.00"),
        proposed_emi=Decimal("1000.00"),
        kyc_verified=False,
    )
    assert bad.eligible is False
    assert len(bad.reasons) == 3
