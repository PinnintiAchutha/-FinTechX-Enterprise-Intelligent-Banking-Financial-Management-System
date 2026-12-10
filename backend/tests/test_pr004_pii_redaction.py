"""Tests for PII redaction and email masking utilities (PR 004)."""
from apps.common.redaction import mask_email, redact_dict


def test_mask_email():
    assert mask_email("alex.morgan@fintechx.demo") == "al***@fintechx.demo"
    assert mask_email("invalid") == "***"


def test_redact_nested_payload():
    data = {
        "email": "user@test.com",
        "password": "SecretPassword!",
        "nested": {"pin": "4321", "amount": "100.00"},
        "items": [{"token": "jwt-123", "status": "OK"}],
    }
    redacted = redact_dict(data)
    assert redacted["password"] == "***REDACTED***"
    assert redacted["nested"]["pin"] == "***REDACTED***"
    assert redacted["nested"]["amount"] == "100.00"
    assert redacted["items"][0]["token"] == "***REDACTED***"
    assert redacted["items"][0]["status"] == "OK"
