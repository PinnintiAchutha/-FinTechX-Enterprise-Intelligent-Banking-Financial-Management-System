"""Admin account unlock and controlled deactivation helpers with audit logging."""
from apps.accounts_auth.models import User, UserRole
from apps.common.exceptions import ValidationDomainError
from apps.operations.services import AuditService


def unlock_locked_user(*, target_user: User, admin_actor: User) -> User:
    """Clear login lockout counters on a locked user account."""
    if admin_actor.role != UserRole.ADMIN:
        raise ValidationDomainError("Only administrators can unlock locked user accounts.")
    target_user.failed_login_attempts = 0
    target_user.locked_until = None
    target_user.save(update_fields=["failed_login_attempts", "locked_until", "updated_at"])
    AuditService.log(
        actor=admin_actor,
        action="USER_ACCOUNT_UNLOCKED",
        resource_type="User",
        resource_id=str(target_user.id),
    )
    return target_user


def deactivate_user_safely(*, target_user: User, admin_actor: User, reason: str) -> User:
    """Prevent self-deactivation and audit administrative account deactivation."""
    if admin_actor.role != UserRole.ADMIN:
        raise ValidationDomainError("Only administrators can deactivate user accounts.")
    if target_user.id == admin_actor.id:
        raise ValidationDomainError("Administrators cannot deactivate their own account.")
    target_user.is_active = False
    target_user.save(update_fields=["is_active", "updated_at"])
    AuditService.log(
        actor=admin_actor,
        action="USER_DEACTIVATED",
        resource_type="User",
        resource_id=str(target_user.id),
        metadata={"reason": reason},
    )
    return target_user
