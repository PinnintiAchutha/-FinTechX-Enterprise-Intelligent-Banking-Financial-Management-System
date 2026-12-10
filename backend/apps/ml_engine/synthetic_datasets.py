"""Reproducible synthetic dataset generators for FinTechX local ML training."""
from pathlib import Path

import numpy as np
import pandas as pd


def generate_fraud_dataset(n_samples: int = 2500, seed: int = 42) -> pd.DataFrame:
    """Generate synthetic banking transaction dataset for fraud & anomaly detection."""
    rng = np.random.default_rng(seed)
    amount = rng.exponential(scale=650.0, size=n_samples).clip(5.0, 45000.0)
    hour_of_day = rng.integers(0, 24, size=n_samples)
    tx_velocity_24h = rng.poisson(lam=2.2, size=n_samples).clip(0, 25)
    balance = rng.uniform(500.0, 80000.0, size=n_samples)
    amount_to_balance_ratio = np.clip(amount / balance, 0.001, 2.5)
    is_new_beneficiary = rng.binomial(1, 0.25, size=n_samples)
    channel_code = rng.integers(0, 3, size=n_samples)  # 0=WEB, 1=MOBILE, 2=API

    risk_logit = (
        -4.2
        + 0.00018 * amount
        + 2.4 * amount_to_balance_ratio
        + 0.35 * tx_velocity_24h
        + 1.1 * is_new_beneficiary
        + 1.3 * ((hour_of_day < 5) | (hour_of_day > 23)).astype(float)
    )
    prob = 1.0 / (1.0 + np.exp(-risk_logit))
    is_fraud = (rng.uniform(0, 1, size=n_samples) < prob).astype(int)

    return pd.DataFrame(
        {
            "amount": np.round(amount, 2),
            "hour_of_day": hour_of_day,
            "tx_velocity_24h": tx_velocity_24h,
            "amount_to_balance_ratio": np.round(amount_to_balance_ratio, 4),
            "is_new_beneficiary": is_new_beneficiary,
            "channel_code": channel_code,
            "is_fraud": is_fraud,
        }
    )


def generate_credit_dataset(n_samples: int = 2000, seed: int = 42) -> pd.DataFrame:
    """Generate synthetic credit bureau & behavioral dataset for credit score & risk."""
    rng = np.random.default_rng(seed)
    annual_income = rng.uniform(22000.0, 260000.0, size=n_samples)
    debt_to_income = rng.uniform(0.03, 0.78, size=n_samples)
    credit_utilization = rng.uniform(0.02, 0.98, size=n_samples)
    late_payments_12m = rng.poisson(lam=0.7, size=n_samples).clip(0, 8)
    account_age_months = rng.integers(3, 180, size=n_samples)
    avg_balance = rng.uniform(200.0, 75000.0, size=n_samples)
    kyc_verified = rng.binomial(1, 0.85, size=n_samples)

    raw_score = (
        670.0
        + (annual_income / 250000.0) * 60.0
        - debt_to_income * 145.0
        - credit_utilization * 120.0
        - late_payments_12m * 32.0
        + (account_age_months / 180.0) * 55.0
        + kyc_verified * 25.0
        + rng.normal(0.0, 18.0, size=n_samples)
    )
    credit_score = np.clip(np.round(raw_score), 300, 850).astype(int)
    default_risk = ((credit_score < 610) | ((debt_to_income > 0.55) & (late_payments_12m >= 2))).astype(int)

    return pd.DataFrame(
        {
            "annual_income": np.round(annual_income, 2),
            "debt_to_income": np.round(debt_to_income, 4),
            "credit_utilization": np.round(credit_utilization, 4),
            "late_payments_12m": late_payments_12m,
            "account_age_months": account_age_months,
            "avg_balance": np.round(avg_balance, 2),
            "kyc_verified": kyc_verified,
            "credit_score": credit_score,
            "default_risk": default_risk,
        }
    )


def generate_loan_eligibility_dataset(n_samples: int = 2000, seed: int = 42) -> pd.DataFrame:
    """Generate synthetic underwriting dataset for loan eligibility classification."""
    rng = np.random.default_rng(seed)
    annual_income = rng.uniform(20000.0, 240000.0, size=n_samples)
    requested_amount = rng.uniform(1000.0, 200000.0, size=n_samples)
    tenure_months = rng.choice([12, 24, 36, 48, 60, 84, 120], size=n_samples)
    existing_monthly_debt = rng.uniform(0.0, 2800.0, size=n_samples)
    proposed_emi = (requested_amount * 1.15) / tenure_months
    monthly_income = annual_income / 12.0
    dti_ratio = np.clip((existing_monthly_debt + proposed_emi) / monthly_income, 0.02, 1.5)
    kyc_verified = rng.binomial(1, 0.88, size=n_samples)

    eligible = (
        (dti_ratio <= 0.48)
        & (kyc_verified == 1)
        & (requested_amount <= annual_income * 2.5)
    ).astype(int)

    return pd.DataFrame(
        {
            "annual_income": np.round(annual_income, 2),
            "requested_amount": np.round(requested_amount, 2),
            "tenure_months": tenure_months,
            "existing_monthly_debt": np.round(existing_monthly_debt, 2),
            "proposed_emi": np.round(proposed_emi, 2),
            "dti_ratio": np.round(dti_ratio, 4),
            "kyc_verified": kyc_verified,
            "eligible": eligible,
        }
    )


def generate_segmentation_dataset(n_samples: int = 1500, seed: int = 42) -> pd.DataFrame:
    """Generate synthetic behavioral dataset for K-Means customer segmentation."""
    rng = np.random.default_rng(seed)
    monthly_income = rng.uniform(2500.0, 22000.0, size=n_samples)
    savings_rate = rng.uniform(0.02, 0.45, size=n_samples)
    monthly_spend = monthly_income * (1.0 - savings_rate)
    tx_frequency = rng.integers(4, 75, size=n_samples)
    discretionary_ratio = rng.uniform(0.10, 0.70, size=n_samples)
    digital_channel_share = rng.uniform(0.30, 1.00, size=n_samples)

    return pd.DataFrame(
        {
            "monthly_spend": np.round(monthly_spend, 2),
            "savings_rate": np.round(savings_rate, 4),
            "tx_frequency": tx_frequency,
            "discretionary_ratio": np.round(discretionary_ratio, 4),
            "digital_channel_share": np.round(digital_channel_share, 4),
        }
    )


def export_all_synthetic_datasets(output_dir: Path) -> dict[str, Path]:
    datasets_dir = output_dir / "datasets"
    datasets_dir.mkdir(parents=True, exist_ok=True)
    files = {
        "fraud": (datasets_dir / "fraud_transactions.csv", generate_fraud_dataset()),
        "credit": (datasets_dir / "credit_risk.csv", generate_credit_dataset()),
        "loan": (datasets_dir / "loan_eligibility.csv", generate_loan_eligibility_dataset()),
        "segmentation": (datasets_dir / "customer_behavior.csv", generate_segmentation_dataset()),
    }
    saved = {}
    for key, (path, df) in files.items():
        df.to_csv(path, index=False)
        saved[key] = path
    return saved
