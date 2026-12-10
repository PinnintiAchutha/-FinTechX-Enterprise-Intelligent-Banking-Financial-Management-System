"""Tests for step-up MFA authentication policy (PR 027)."""
from decimal import Decimal

from apps.accounts_auth.step_up import requires_step_up_mfa


def test_step_up_mfa_policy():
    assert requires_step_up_mfa(action="CHANGE_PIN") is True
    assert requires_step_up_mfa(action="TRANSFER", amount=Decimal("7500.00")) is True
    assert requires_step_up_mfa(action="TRANSFER", amount=Decimal("250.00")) is False
