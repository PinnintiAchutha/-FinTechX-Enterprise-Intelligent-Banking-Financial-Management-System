"""Tests for scoped API rate-limit throttle classes (PR 005)."""
from apps.common.throttles import (
    ExportRateThrottle,
    LoginBurstThrottle,
    MLInferenceThrottle,
    TransferRateThrottle,
)
from django.test import RequestFactory


def test_throttle_scopes_and_rates():
    assert LoginBurstThrottle.scope == "login_burst"
    assert LoginBurstThrottle.rate == "10/minute"
    assert TransferRateThrottle.rate == "30/minute"
    assert ExportRateThrottle.rate == "15/minute"
    assert MLInferenceThrottle.rate == "40/minute"

    rf = RequestFactory()
    req = rf.post("/api/v1/auth/login/", REMOTE_ADDR="10.0.0.1")
    throttle = LoginBurstThrottle()
    assert "login_burst" in throttle.get_cache_key(req, None)
