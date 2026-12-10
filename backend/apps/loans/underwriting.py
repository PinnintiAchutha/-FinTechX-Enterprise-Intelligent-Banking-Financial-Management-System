"""Deterministic loan underwriting policy rules complementing ML eligibility."""
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class UnderwritingDecision:
    eligible: bool
    dti_ratio: Decimal
    reasons: list[str]


def evaluate_underwriting_policy(
    *,
    annual_income: Decimal,
    requested_amount: Decimal,
    existing_monthly_debt: Decimal,
    proposed_emi: Decimal,
    kyc_verified: bool,
    max_dti_ratio: Decimal = Decimal("0.50"),
) -> UnderwritingDecision:
    """Evaluate debt-to-income ceiling, income multiplier, and KYC gate."""
    reasons: list[str] = []
    if not kyc_verified:
        reasons.append("Customer KYC must be verified before loan approval.")
    monthly_income = max(Decimal("1.00"), annual_income / Decimal("12"))
    dti = ((existing_monthly_debt + proposed_emi) / monthly_income).quantize(Decimal("0.0001"))
    if dti > max_dti_ratio:
        reasons.append(f"Debt-to-income ratio {dti} exceeds policy ceiling {max_dti_ratio}.")
    if requested_amount > annual_income * Decimal("4"):
        reasons.append("Requested loan exceeds 4x declared annual income cap.")
    return UnderwritingDecision(eligible=len(reasons) == 0, dti_ratio=dti, reasons=reasons)
