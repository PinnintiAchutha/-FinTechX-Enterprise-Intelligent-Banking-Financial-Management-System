"""Tests for device fingerprinting and anomalous login IP notifications (PR 019)."""
import pytest
from apps.accounts_auth.session_security import (
    check_new_login_ip_and_notify,
    compute_device_fingerprint,
)
from apps.operations.models import Notification


@pytest.mark.django_db
def test_device_fingerprint_and_new_ip_alert(customer_user):
    fp1 = compute_device_fingerprint(user_agent="Mozilla/5.0", accept_language="en-US")
    fp2 = compute_device_fingerprint(user_agent="Mozilla/5.0", accept_language="en-US")
    assert fp1 == fp2 and len(fp1) == 32

    customer_user.last_login_ip = "10.0.0.5"
    customer_user.save(update_fields=["last_login_ip"])

    assert check_new_login_ip_and_notify(user=customer_user, current_ip="10.0.0.5") is False
    assert check_new_login_ip_and_notify(user=customer_user, current_ip="203.0.113.42") is True
    assert Notification.objects.filter(user=customer_user, category="SECURITY").exists()
