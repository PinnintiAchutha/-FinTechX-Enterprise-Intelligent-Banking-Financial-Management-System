"""Tests for simulated card CVV, embossing name, and expiry checks (PR 010)."""
import pytest
from apps.cards.security import generate_simulated_cvv, is_card_expired, sanitize_cardholder_name
from apps.common.exceptions import ValidationDomainError


def test_card_security_helpers():
    cvv = generate_simulated_cvv(card_token="CRD-ABC123")
    assert len(cvv) == 3 and cvv.isdigit()
    assert sanitize_cardholder_name("Alex Morgan-99!") == "ALEX MORGAN-"
    with pytest.raises(ValidationDomainError):
        sanitize_cardholder_name("1")
    assert is_card_expired(expiry_month=5, expiry_year=2025, current_year=2026, current_month=1)
    assert not is_card_expired(expiry_month=12, expiry_year=2028, current_year=2026, current_month=12)
