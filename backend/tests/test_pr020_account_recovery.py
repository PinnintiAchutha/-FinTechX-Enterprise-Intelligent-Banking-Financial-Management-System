"""Tests for admin account unlock and safe deactivation (PR 020)."""
from datetime import timedelta

import pytest
from apps.accounts_auth.account_recovery import deactivate_user_safely, unlock_locked_user
from apps.accounts_auth.models import UserRole
from apps.common.exceptions import ValidationDomainError
from apps.operations.models import AuditLog
from django.utils import timezone


@pytest.mark.django_db
def test_admin_unlock_and_safe_deactivation(customer_user, role_clients):
    _, admin = role_clients[UserRole.ADMIN]
    _, employee = role_clients[UserRole.EMPLOYEE]

    customer_user.failed_login_attempts = 5
    customer_user.locked_until = timezone.now() + timedelta(minutes=15)
    customer_user.save()

    with pytest.raises(ValidationDomainError):
        unlock_locked_user(target_user=customer_user, admin_actor=employee)

    unlocked = unlock_locked_user(target_user=customer_user, admin_actor=admin)
    assert unlocked.is_locked is False
    assert unlocked.failed_login_attempts == 0
    assert AuditLog.objects.filter(action="USER_ACCOUNT_UNLOCKED").exists()

    with pytest.raises(ValidationDomainError):
        deactivate_user_safely(target_user=admin, admin_actor=admin, reason="self")

    deactivated = deactivate_user_safely(target_user=customer_user, admin_actor=admin, reason="KYC fraud")
    assert deactivated.is_active is False
