"""Signed time-limited password reset token service with password reuse guard."""
from django.core.signing import BadSignature, SignatureExpired, TimestampSigner

from apps.accounts_auth.models import User
from apps.common.exceptions import ValidationDomainError

RESET_SALT = "fintechx-password-reset"


def generate_password_reset_token(user: User) -> str:
    """Create a signed reset token bound to user ID and password hash prefix."""
    signer = TimestampSigner(salt=RESET_SALT)
    payload = f"{user.id}:{user.password[:16]}"
    return signer.sign(payload)


def confirm_password_reset(*, token: str, new_password: str, max_age_seconds: int = 1800) -> User:
    """Verify signed token, prevent password reuse, and apply new password."""
    signer = TimestampSigner(salt=RESET_SALT)
    try:
        raw = signer.unsign(token, max_age=max_age_seconds)
    except SignatureExpired:
        raise ValidationDomainError("Password reset token has expired.")
    except BadSignature:
        raise ValidationDomainError("Invalid password reset token.")

    user_id, pwd_sig = raw.split(":", 1)
    user = User.objects.filter(pk=user_id, is_active=True).first()
    if not user or user.password[:16] != pwd_sig:
        raise ValidationDomainError("Password reset token is no longer valid.")
    if user.check_password(new_password):
        raise ValidationDomainError("New password must differ from your current password.")
    user.set_password(new_password)
    user.save(update_fields=["password", "updated_at"])
    return user
