"""Tests for bulk category notification operations (PR 058)."""
import pytest
from apps.operations.models import NotificationCategory
from apps.operations.notification_ops import (
    mark_category_notifications_read,
    unread_counts_by_category,
)
from apps.operations.services import NotificationService


@pytest.mark.django_db
def test_category_notification_ops(customer_user):
    NotificationService.notify(
        user=customer_user, title="Tx1", message="m1", category=NotificationCategory.TRANSACTION
    )
    NotificationService.notify(
        user=customer_user, title="Sec1", message="m2", category=NotificationCategory.SECURITY
    )
    counts = unread_counts_by_category(user=customer_user)
    assert counts["TRANSACTION"] == 1
    assert counts["SECURITY"] == 1

    updated = mark_category_notifications_read(user=customer_user, category="TRANSACTION")
    assert updated == 1
    assert "TRANSACTION" not in unread_counts_by_category(user=customer_user)
