"""Tests for staff/admin CIDR IP allowlist policy (PR 012)."""
import pytest
from apps.accounts_auth.network_policy import enforce_staff_ip_policy, is_ip_in_allowlist
from apps.common.exceptions import ValidationDomainError


def test_ip_allowlist_checks():
    cidrs = ["10.0.0.0/8", "192.168.1.0/24", "127.0.0.1/32"]
    assert is_ip_in_allowlist("10.12.4.5", cidrs)
    assert is_ip_in_allowlist("127.0.0.1", cidrs)
    assert not is_ip_in_allowlist("8.8.8.8", cidrs)
    assert not is_ip_in_allowlist("not-an-ip", cidrs)
    enforce_staff_ip_policy("192.168.1.45", cidrs)
    with pytest.raises(ValidationDomainError):
        enforce_staff_ip_policy("8.8.8.8", cidrs)
