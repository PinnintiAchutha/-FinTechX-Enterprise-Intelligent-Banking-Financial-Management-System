"""Category-based bulk notification read and unread counter helpers."""
from django.db.models import Count
from django.utils import timezone

from apps.operations.models import Notification


def mark_category_notifications_read(*, user, category: str) -> int:
    """Mark all unread notifications in a category as read."""
    return Notification.objects.filter(
        user=user, category=category.upper(), is_read=False
    ).update(is_read=True, read_at=timezone.now())


def unread_counts_by_category(*, user) -> dict[str, int]:
    """Return mapping of notification category to unread count."""
    rows = (
        Notification.objects.filter(user=user, is_read=False)
        .values("category")
        .annotate(cnt=Count("id"))
    )
    return {r["category"]: r["cnt"] for r in rows}
