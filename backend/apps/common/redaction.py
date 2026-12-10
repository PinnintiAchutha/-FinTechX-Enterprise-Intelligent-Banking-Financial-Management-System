"""PII redaction and safe logging utilities for financial and identity payloads."""
from typing import Any

SENSITIVE_KEYS = {
    "password",
    "current_password",
    "new_password",
    "pin",
    "current_pin",
    "new_pin",
    "token",
    "access",
    "refresh",
    "secret",
    "document_number",
    "card_number",
    "cvv",
}


def mask_email(email: str) -> str:
    """Mask local part of an email address while preserving domain."""
    if not email or "@" not in email:
        return "***"
    local, domain = email.split("@", 1)
    prefix = local[:2] if len(local) >= 2 else local[:1]
    return f"{prefix}***@{domain}"


def redact_dict(payload: Any) -> Any:
    """Recursively redact sensitive fields in dictionaries and lists."""
    if isinstance(payload, dict):
        sanitized = {}
        for key, value in payload.items():
            if str(key).lower() in SENSITIVE_KEYS:
                sanitized[key] = "***REDACTED***"
            else:
                sanitized[key] = redact_dict(value)
        return sanitized
    if isinstance(payload, list):
        return [redact_dict(item) for item in payload]
    return payload
