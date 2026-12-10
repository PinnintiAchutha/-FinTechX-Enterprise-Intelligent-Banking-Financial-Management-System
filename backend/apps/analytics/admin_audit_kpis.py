"""Admin audit log event breakdown and frequency summary."""
from django.db.models import Count

from apps.operations.models import AuditLog


def compute_audit_event_breakdown(limit: int = 15) -> list[dict]:
    """Return top AuditLog action counts grouped by action and status."""
    rows = (
        AuditLog.objects.values("action", "status")
        .annotate(count=Count("id"))
        .order_by("-count")[:limit]
    )
    return list(rows)
