"""Versioned Django cache wrapper with deterministic key namespacing."""
from collections.abc import Callable
from typing import Any

from django.core.cache import cache


def cached_fetch(*, namespace: str, key_id: str, loader: Callable[[], Any], ttl_seconds: int = 300) -> Any:
    """Fetch cached payload or compute and store with TTL."""
    cache_key = f"fx:{namespace}:{key_id}"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached
    value = loader()
    cache.set(cache_key, value, timeout=ttl_seconds)
    return value


def invalidate_cached(*, namespace: str, key_id: str) -> None:
    cache.delete(f"fx:{namespace}:{key_id}")
