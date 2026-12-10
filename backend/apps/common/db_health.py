"""Database connection health probe with latency measurement."""
import time

from django.db import connections


def check_database_connection(alias: str = "default") -> dict:
    """Execute lightweight SELECT 1 probe and report status + latency in milliseconds."""
    start = time.perf_counter()
    try:
        conn = connections[alias]
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        elapsed_ms = round((time.perf_counter() - start) * 1000.0, 2)
        return {"status": "ok", "alias": alias, "latency_ms": elapsed_ms}
    except Exception as exc:
        elapsed_ms = round((time.perf_counter() - start) * 1000.0, 2)
        return {"status": "error", "alias": alias, "latency_ms": elapsed_ms, "detail": str(exc)}
