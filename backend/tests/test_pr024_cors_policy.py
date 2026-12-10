"""Tests for CORS origin policy validator (PR 024)."""
import pytest
from apps.common.cors_policy import validate_cors_origins
from apps.common.exceptions import ValidationDomainError


def test_cors_origin_validator():
    assert validate_cors_origins(["https://app.fintechx.example/"]) == ["https://app.fintechx.example"]
    assert validate_cors_origins(["http://localhost:5173"], allow_http_localhost=True) == [
        "http://localhost:5173"
    ]
    with pytest.raises(ValidationDomainError):
        validate_cors_origins(["*"])
    with pytest.raises(ValidationDomainError):
        validate_cors_origins(["http://app.fintechx.example"])
