"""Tests for email verification token signing and confirmation (PR 017)."""
import pytest
from apps.accounts_auth.email_verification import (
    generate_email_verification_token,
    verify_email_token,
)
from apps.common.exceptions import ValidationDomainError


@pytest.mark.django_db
def test_email_verification_roundtrip(customer_user):
    assert customer_user.is_email_verified is False
    tok = generate_email_verification_token(customer_user)
    verified = verify_email_token(token=tok)
    assert verified.is_email_verified is True

    with pytest.raises(ValidationDomainError):
        verify_email_token(token=tok + "tampered")
