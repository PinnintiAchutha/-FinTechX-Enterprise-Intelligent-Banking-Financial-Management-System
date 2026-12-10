"""Tests for one-time MFA backup recovery codes (PR 023)."""
from apps.accounts_auth.mfa_recovery import consume_mfa_backup_code, generate_mfa_backup_codes


def test_mfa_backup_codes_single_use():
    plain, hashed = generate_mfa_backup_codes(count=4)
    assert len(plain) == 4 and len(hashed) == 4

    ok, remaining = consume_mfa_backup_code(candidate=plain[1], hashed_codes=hashed)
    assert ok is True
    assert len(remaining) == 3

    replay_ok, _ = consume_mfa_backup_code(candidate=plain[1], hashed_codes=remaining)
    assert replay_ok is False
