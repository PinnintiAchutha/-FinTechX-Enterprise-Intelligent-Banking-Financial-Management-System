"""Tests for safe transaction CSV exporter (PR 053)."""
import pytest
from apps.transfers.exporters import export_account_transactions_csv


@pytest.mark.django_db
def test_export_account_transactions_csv(funded_account):
    csv_text = export_account_transactions_csv(funded_account)
    assert "Reference,Type,Amount,Balance After" in csv_text
    assert "DEPOSIT,20000.00,20000.00" in csv_text
