"""Tests for signed password reset token lifecycle (PR 016)."""
import pytest
from apps.accounts_auth.password_reset import (
    confirm_password_reset,
    generate_password_reset_token,
)
from apps.common.exceptions import ValidationDomainError


@pytest.mark.django_db
def test_password_reset_flow_and_single_use(customer_user):
    token = generate_password_reset_token(customer_user)

    with pytest.raises(ValidationDomainError):
        confirm_password_reset(token=token, new_password="TestPass@2026!")

    updated = confirm_password_reset(token=token, new_password="ResetPass@2027!")
    assert updated.check_password("ResetPass@2027!")

    # Token bound to old password hash cannot be replayed
    with pytest.raises(ValidationDomainError):
        confirm_password_reset(token=token, new_password="AnotherPass@2028!")
