"""Edge-case tests for account lockout recovery, email casing, and inactive users (PR 029)."""
from datetime import timedelta

import pytest
from apps.accounts_auth.services import AuthService
from apps.common.exceptions import ValidationDomainError
from django.utils import timezone


@pytest.mark.django_db
def test_case_insensitive_login_and_expired_lockout_recovery(customer_user):
    customer_user.failed_login_attempts = 5
    customer_user.locked_until = timezone.now() - timedelta(minutes=1)
    customer_user.save()

    authed = AuthService.authenticate_user(
        email=customer_user.email.upper(), password="TestPass@2026!"
    )
    assert authed.id == customer_user.id
    assert authed.failed_login_attempts == 0


@pytest.mark.django_db
def test_inactive_user_cannot_authenticate(customer_user):
    customer_user.is_active = False
    customer_user.save(update_fields=["is_active"])
    with pytest.raises(ValidationDomainError):
        AuthService.authenticate_user(email=customer_user.email, password="TestPass@2026!")
