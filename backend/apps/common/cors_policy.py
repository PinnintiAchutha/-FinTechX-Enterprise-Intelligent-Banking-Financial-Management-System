"""Strict CORS origin validator for production security hardening."""
from urllib.parse import urlparse

from apps.common.exceptions import ValidationDomainError


def validate_cors_origins(origins: list[str], *, allow_http_localhost: bool = False) -> list[str]:
    """Ensure production CORS origins exclude wildcards and insecure schemes."""
    validated = []
    for origin in origins:
        cleaned = (origin or "").strip().rstrip("/")
        if not cleaned or cleaned == "*":
            raise ValidationDomainError("Wildcard or empty CORS origins are not allowed.")
        parsed = urlparse(cleaned)
        is_local = parsed.hostname in {"localhost", "127.0.0.1"}
        if parsed.scheme != "https" and not (allow_http_localhost and is_local and parsed.scheme == "http"):
            raise ValidationDomainError(f"Insecure CORS origin scheme: {cleaned}")
        validated.append(cleaned)
    return validated
