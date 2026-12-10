"""Tests verifying Transaction composite index presence (PR 032)."""
from apps.transfers.models import Transaction


def test_transaction_composite_index_defined():
    indexed_field_sets = [tuple(idx.fields) for idx in Transaction._meta.indexes]
    assert ("account", "transaction_type", "created_at") in indexed_field_sets
