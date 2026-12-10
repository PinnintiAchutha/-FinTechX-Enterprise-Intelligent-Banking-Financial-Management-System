"""Tests verifying EMISchedule and FraudAlert composite indexes (PR 034)."""
from apps.loans.models import EMISchedule
from apps.risk_fraud.models import FraudAlert


def test_emi_and_fraud_indexes_defined():
    emi_fields = [tuple(idx.fields) for idx in EMISchedule._meta.indexes]
    fraud_fields = [tuple(idx.fields) for idx in FraudAlert._meta.indexes]
    assert ("status", "due_date") in emi_fields
    assert ("customer", "status") in fraud_fields
