"""Tests for SecurityHeadersMiddleware (PR 001)."""
from apps.common.security_middleware import SecurityHeadersMiddleware
from django.http import HttpResponse
from django.test import RequestFactory


def test_security_headers_added_on_api_routes():
    rf = RequestFactory()
    mw = SecurityHeadersMiddleware(lambda req: HttpResponse("ok"))
    res = mw(rf.get("/api/v1/banking/accounts/"))
    assert res["X-Content-Type-Options"] == "nosniff"
    assert res["Referrer-Policy"] == "strict-origin-when-cross-origin"
    assert "no-store" in res["Cache-Control"]
    assert res["Pragma"] == "no-cache"


def test_security_headers_skip_no_store_on_non_api():
    rf = RequestFactory()
    mw = SecurityHeadersMiddleware(lambda req: HttpResponse("ok"))
    res = mw(rf.get("/health/"))
    assert res["X-Content-Type-Options"] == "nosniff"
    assert "Cache-Control" not in res
