"""Tests for versioned cache helper and invalidation (PR 036)."""
from apps.common.cache_helpers import cached_fetch, invalidate_cached


def test_cached_fetch_and_invalidation():
    calls = {"count": 0}

    def loader():
        calls["count"] += 1
        return {"rate": "3.75"}

    invalidate_cached(namespace="rates", key_id="savings")
    first = cached_fetch(namespace="rates", key_id="savings", loader=loader, ttl_seconds=60)
    second = cached_fetch(namespace="rates", key_id="savings", loader=loader, ttl_seconds=60)
    assert first == second == {"rate": "3.75"}
    assert calls["count"] == 1

    invalidate_cached(namespace="rates", key_id="savings")
    cached_fetch(namespace="rates", key_id="savings", loader=loader, ttl_seconds=60)
    assert calls["count"] == 2
