"""Tests for enterprise password complexity policy (PR 022)."""
import pytest
from apps.accounts_auth.password_policy import validate_enterprise_password
from apps.common.exceptions import ValidationDomainError


def test_enterprise_password_policy():
    assert validate_enterprise_password("V@ult9Guard#2026") == "V@ult9Guard#2026"
    for bad in ["Short1!", "FinTechX@2026!", "alllowercase123!", "ALLUPPERCASE123!", "NoDigitsHere@!"]:
        with pytest.raises(ValidationDomainError):
            validate_enterprise_password(bad)
