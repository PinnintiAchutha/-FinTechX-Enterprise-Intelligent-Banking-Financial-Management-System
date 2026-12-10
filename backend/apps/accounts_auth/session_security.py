"""Device fingerprint hashing and anomalous login IP detection."""
import hashlib

from apps.operations.models import NotificationCategory
from apps.operations.services import NotificationService


def compute_device_fingerprint(*, user_agent: str, accept_language: str = "") -> str:
    """Compute a stable SHA-256 fingerprint for browser/client metadata."""
    raw = f"{(user_agent or '').strip()}|{(accept_language or '').strip()}"
    return hashlib.sha256(raw.encode()).hexdigest()[:32]


def check_new_login_ip_and_notify(*, user, current_ip: str | None) -> bool:
    """Return True and notify user if login IP differs from previous recorded IP."""
    if not current_ip or not user.last_login_ip:
        return False
    if user.last_login_ip != current_ip:
        NotificationService.notify(
            user=user,
            title="New Login Location Detected",
            message=f"Sign-in observed from IP {current_ip} (previous: {user.last_login_ip}).",
            category=NotificationCategory.SECURITY,
        )
        return True
    return False
