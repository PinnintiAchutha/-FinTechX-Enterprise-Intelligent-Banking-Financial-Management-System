"""Data quality and invariant tests for synthetic ML training datasets (PR 074)."""
from apps.ml_engine.synthetic_datasets import (
    generate_credit_dataset,
    generate_fraud_dataset,
    generate_loan_eligibility_dataset,
    generate_segmentation_dataset,
)


def test_synthetic_datasets_have_no_nulls_and_valid_ranges():
    fdf = generate_fraud_dataset(500)
    assert fdf.isna().sum().sum() == 0
    assert set(fdf["is_fraud"].unique()).issubset({0, 1})
    assert (fdf["amount"] >= 5.0).all()

    cdf = generate_credit_dataset(500)
    assert cdf.isna().sum().sum() == 0
    assert ((cdf["credit_score"] >= 300) & (cdf["credit_score"] <= 850)).all()

    ldf = generate_loan_eligibility_dataset(500)
    assert ldf.isna().sum().sum() == 0
    assert set(ldf["eligible"].unique()).issubset({0, 1})

    sdf = generate_segmentation_dataset(500)
    assert sdf.isna().sum().sum() == 0
    assert ((sdf["savings_rate"] >= 0.0) & (sdf["savings_rate"] <= 1.0)).all()
