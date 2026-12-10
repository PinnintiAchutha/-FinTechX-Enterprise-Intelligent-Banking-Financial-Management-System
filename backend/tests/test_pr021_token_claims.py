"""Tests for JWT claim verification helper (PR 021)."""
import pytest
from apps.accounts_auth.services import AuthService
from apps.accounts_auth.token_claims import decode_and_validate_access_token
from apps.common.exceptions import ValidationDomainError


@pytest.mark.django_db
def test_decode_and_validate_jwt_claims(customer_user):
    tokens = AuthService.issue_tokens(customer_user)
    claims = decode_and_validate_access_token(tokens["access"])
    assert claims["user_id"] == str(customer_user.id)
    assert "jti" in claims

    with pytest.raises(ValidationDomainError):
        decode_and_validate_access_token("not.a.jwt")
