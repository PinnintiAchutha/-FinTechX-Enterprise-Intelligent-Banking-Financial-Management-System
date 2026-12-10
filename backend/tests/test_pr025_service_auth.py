"""Tests for internal service HMAC token verification (PR 025)."""
import pytest
from apps.accounts_auth.service_auth import (
    build_internal_service_token,
    verify_internal_service_token,
)
from apps.common.exceptions import ValidationDomainError


def test_internal_service_token_roundtrip():
    tok = build_internal_service_token(service_name="celery-worker", secret="sim-key", ts=1700000000)
    assert verify_internal_service_token(token=tok, secret="sim-key", now_ts=1700000050) == "celery-worker"
    with pytest.raises(ValidationDomainError):
        verify_internal_service_token(token=tok, secret="wrong", now_ts=1700000050)
    with pytest.raises(ValidationDomainError):
        verify_internal_service_token(token=tok, secret="sim-key", now_ts=1700000500)
