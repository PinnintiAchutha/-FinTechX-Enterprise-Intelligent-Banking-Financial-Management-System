"""HMAC-SHA256 simulated payment gateway webhook signing and replay protection."""
import hashlib
import hmac
import time

from apps.common.exceptions import ValidationDomainError


def sign_webhook_payload(*, payload: str, secret: str, timestamp: int | None = None) -> tuple[str, int]:
    """Generate timestamped HMAC-SHA256 signature header for simulated webhooks."""
    ts = timestamp if timestamp is not None else int(time.time())
    message = f"{ts}.{payload}".encode()
    digest = hmac.new(secret.encode("utf-8"), message, hashlib.sha256).hexdigest()
    return f"t={ts},v1={digest}", ts


def verify_webhook_signature(
    *,
    payload: str,
    signature_header: str,
    secret: str,
    tolerance_seconds: int = 300,
    now_ts: int | None = None,
) -> bool:
    """Verify HMAC signature using constant-time comparison and replay window."""
    parts = dict(
        item.split("=", 1) for item in signature_header.split(",") if "=" in item
    )
    if "t" not in parts or "v1" not in parts:
        raise ValidationDomainError("Malformed webhook signature header.")
    ts = int(parts["t"])
    current = now_ts if now_ts is not None else int(time.time())
    if abs(current - ts) > tolerance_seconds:
        raise ValidationDomainError("Webhook timestamp outside replay tolerance window.")

    expected_header, _ = sign_webhook_payload(payload=payload, secret=secret, timestamp=ts)
    expected_sig = dict(
        item.split("=", 1) for item in expected_header.split(",") if "=" in item
    )["v1"]
    if not hmac.compare_digest(parts["v1"], expected_sig):
        raise ValidationDomainError("Webhook signature verification failed.")
    return True
