"""Simulated dynamic CVV generation, cardholder formatting, and expiry utilities."""
import hashlib
import hmac
import re

from apps.common.exceptions import ValidationDomainError


def generate_simulated_cvv(*, card_token: str, secret_salt: str | None = None) -> str:
    """Derive a deterministic 3-digit simulated CVV token from card_token."""
    salt = secret_salt or "sim-cvv-salt"  # noqa: S105
    digest = hmac.new(
        salt.encode(), card_token.encode(), hashlib.sha256
    ).hexdigest()
    num = int(digest[:8], 16) % 900 + 100
    return f"{num:03d}"


def sanitize_cardholder_name(full_name: str) -> str:
    """Format cardholder embossing name to uppercase ASCII."""
    cleaned = re.sub(r"[^A-Za-z\s\-]", "", (full_name or "")).strip().upper()
    if len(cleaned) < 2:
        raise ValidationDomainError("Cardholder name must contain at least 2 letters.")
    return cleaned[:26]


def is_card_expired(*, expiry_month: int, expiry_year: int, current_year: int, current_month: int) -> bool:
    return (expiry_year, expiry_month) < (current_year, current_month)
