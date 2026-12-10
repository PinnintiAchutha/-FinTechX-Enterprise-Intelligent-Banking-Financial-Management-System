"""Tests for custom JSON error handlers and ErrorCode registry (PR 003)."""
import json

from apps.common.error_views import ErrorCode, json_404_handler, json_500_handler
from django.test import RequestFactory


def test_json_404_and_500_handlers():
    rf = RequestFactory()
    req = rf.get("/api/v1/unknown-route/")
    r404 = json_404_handler(req)
    assert r404.status_code == 404
    body404 = json.loads(r404.content)
    assert body404["error"]["code"] == ErrorCode.NOT_FOUND

    r500 = json_500_handler(req)
    assert r500.status_code == 500
    body500 = json.loads(r500.content)
    assert body500["error"]["code"] == ErrorCode.INTERNAL_ERROR
