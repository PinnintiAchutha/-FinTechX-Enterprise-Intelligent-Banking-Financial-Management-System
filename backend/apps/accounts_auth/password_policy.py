"""Enterprise password complexity and prohibited banking keyword policy."""
import re

from apps.common.exceptions import ValidationDomainError

PROHIBITED_SUBSTRINGS = ("fintechx", "password", "banking", "123456", "qwerty")


def validate_enterprise_password(password: str) -> str:
    """Enforce uppercase, lowercase, digit, symbol, and dictionary exclusions."""
    if len(password) < 10:
        raise ValidationDomainError("Password must be at least 10 characters.")
    lower = password.lower()
    if any(word in lower for word in PROHIBITED_SUBSTRINGS):
        raise ValidationDomainError("Password contains a prohibited common banking term.")
    if not re.search(r"[A-Z]", password):
        raise ValidationDomainError("Password must include an uppercase letter.")
    if not re.search(r"[a-z]", password):
        raise ValidationDomainError("Password must include a lowercase letter.")
    if not re.search(r"\d", password):
        raise ValidationDomainError("Password must include a digit.")
    if not re.search(r"[^A-Za-z0-9]", password):
        raise ValidationDomainError("Password must include a special character.")
    return password
