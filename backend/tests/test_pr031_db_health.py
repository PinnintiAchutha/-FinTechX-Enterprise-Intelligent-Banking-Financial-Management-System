"""Tests for database connection health probe (PR 031)."""
import pytest
from apps.common.db_health import check_database_connection


@pytest.mark.django_db
def test_database_health_probe():
    res = check_database_connection()
    assert res["status"] == "ok"
    assert res["latency_ms"] >= 0.0
