"""Tests for HMAC-SHA256 payment webhook signing and replay protection (PR 006)."""
import pytest
from apps.common.exceptions import ValidationDomainError
from apps.payments.webhook_security import sign_webhook_payload, verify_webhook_signature


def test_webhook_hmac_roundtrip_and_replay_guard():
    payload = '{"payment_reference":"PAY-123","status":"CAPTURED"}'
    secret = "sim-webhook-secret"
    header, ts = sign_webhook_payload(payload=payload, secret=secret, timestamp=1700000000)

    assert verify_webhook_signature(
        payload=payload, signature_header=header, secret=secret, now_ts=1700000100
    )

    with pytest.raises(ValidationDomainError):
        verify_webhook_signature(
            payload=payload, signature_header=header, secret=secret, now_ts=1700001000
        )

    with pytest.raises(ValidationDomainError):
        verify_webhook_signature(
            payload=payload, signature_header=header, secret="wrong-secret", now_ts=1700000100
        )
