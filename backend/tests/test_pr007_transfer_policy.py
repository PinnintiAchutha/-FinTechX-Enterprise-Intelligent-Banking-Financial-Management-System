"""Tests for transfer channel caps and memo sanitization (PR 007)."""
from decimal import Decimal

import pytest
from apps.common.exceptions import ValidationDomainError
from apps.transfers.policy import (
    enforce_channel_single_transfer_cap,
    sanitize_transfer_description,
)


def test_sanitize_transfer_description():
    assert sanitize_transfer_description("  <script>Invoice #12</script>  ") == "scriptInvoice #12/script"
    assert sanitize_transfer_description("   ") == "Money Transfer"


def test_channel_single_transfer_cap():
    enforce_channel_single_transfer_cap(Decimal("5000.00"), "MOBILE")
    with pytest.raises(ValidationDomainError):
        enforce_channel_single_transfer_cap(Decimal("30000.00"), "MOBILE")
    with pytest.raises(ValidationDomainError):
        enforce_channel_single_transfer_cap(Decimal("100.00"), "FAX")
