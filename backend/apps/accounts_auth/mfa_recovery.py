"""One-time MFA backup recovery codes with PBKDF2 hashing."""
import secrets

from django.contrib.auth.hashers import check_password, make_password


def generate_mfa_backup_codes(count: int = 8) -> tuple[list[str], list[str]]:
    """Return (plaintext_codes_for_display_once, hashed_codes_for_storage)."""
    plain_codes = [f"{secrets.token_hex(2).upper()}-{secrets.token_hex(2).upper()}" for _ in range(count)]
    hashed_codes = [make_password(code) for code in plain_codes]
    return plain_codes, hashed_codes


def consume_mfa_backup_code(*, candidate: str, hashed_codes: list[str]) -> tuple[bool, list[str]]:
    """Verify and consume a single-use hashed MFA recovery code."""
    normalized = (candidate or "").strip().upper()
    for idx, stored in enumerate(hashed_codes):
        if check_password(normalized, stored):
            remaining = hashed_codes[:idx] + hashed_codes[idx + 1 :]
            return True, remaining
    return False, hashed_codes
