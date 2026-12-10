"""What-if credit score simulator projecting score deltas under financial improvements."""
from apps.ml_engine.services import CreditRiskService


def simulate_credit_score_scenarios(
    *,
    annual_income: float,
    debt_to_income: float,
    credit_utilization: float,
    late_payments_12m: int,
    account_age_months: int,
    avg_balance: float,
    kyc_verified: bool,
) -> dict:
    """Compare baseline ML credit score with debt-reduction and KYC-completion scenarios."""
    baseline = CreditRiskService.predict(
        annual_income=annual_income,
        debt_to_income=debt_to_income,
        credit_utilization=credit_utilization,
        late_payments_12m=late_payments_12m,
        account_age_months=account_age_months,
        avg_balance=avg_balance,
        kyc_verified=kyc_verified,
    )
    lower_util = CreditRiskService.predict(
        annual_income=annual_income,
        debt_to_income=max(0.05, debt_to_income * 0.7),
        credit_utilization=min(0.15, credit_utilization),
        late_payments_12m=late_payments_12m,
        account_age_months=account_age_months,
        avg_balance=avg_balance,
        kyc_verified=True,
    )
    return {
        "baseline": baseline,
        "optimized_scenario": lower_util,
        "projected_score_gain": lower_util["predicted_credit_score"] - baseline["predicted_credit_score"],
    }
