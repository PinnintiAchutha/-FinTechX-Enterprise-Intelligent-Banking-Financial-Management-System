"""Tests for banking identifiers, IBAN MOD-97, phone, and PIN validators (PR 002)."""
import pytest
from apps.common.exceptions import ValidationDomainError
from apps.common.validators import (
    validate_card_pin_strength,
    validate_iban_format,
    validate_ifsc_or_routing,
    validate_phone_e164,
)


def test_routing_validator():
    assert validate_ifsc_or_routing(" fxus0001 ") == "FXUS0001"
    with pytest.raises(ValidationDomainError):
        validate_ifsc_or_routing("AB-1")


def test_iban_mod97_validator():
    assert validate_iban_format("GB82 WEST 1234 5698 7654 32") == "GB82WEST12345698765432"
    with pytest.raises(ValidationDomainError):
        validate_iban_format("GB82WEST12345698765433")


def test_phone_validator():
    assert validate_phone_e164("+1 (212) 555-0199") == "+12125550199"
    with pytest.raises(ValidationDomainError):
        validate_phone_e164("123")


def test_pin_strength_validator():
    assert validate_card_pin_strength("7391") == "7391"
    for weak in ["1111", "1234", "9876", "12a4"]:
        with pytest.raises(ValidationDomainError):
            validate_card_pin_strength(weak)
