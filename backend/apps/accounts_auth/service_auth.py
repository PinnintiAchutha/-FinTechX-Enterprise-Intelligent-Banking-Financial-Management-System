"""Internal service-to-service HMAC assertion helpers for background workers."""
import hashlib
import hmac
import time

from apps.common.exceptions import ValidationDomainError


def build_internal_service_token(*, service_name: str, secret: str, ts: int | None = None) -> str:
    issued = ts if ts is not None else int(time.time())
    sig = hmac.new(secret.encode(), f"{service_name}:{issued}".encode(), hashlib.sha256).hexdigest()
    return f"{service_name}.{issued}.{sig}"


def verify_internal_service_token(
    *, token: str, secret: str, max_skew_seconds: int = 120, now_ts: int | None = None
) -> str:
    parts = (token or "").split(".")
    if len(parts) != 3:
        raise ValidationDomainError("Malformed internal service token.")
    service_name, ts_str, sig = parts
    ts = int(ts_str)
    current = now_ts if now_ts is not None else int(time.time())
    if abs(current - ts) > max_skew_seconds:
        raise ValidationDomainError("Internal service token expired.")
    expected = hmac.new(secret.encode(), f"{service_name}:{ts}".encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):
        raise ValidationDomainError("Invalid internal service signature.")
    return service_name
