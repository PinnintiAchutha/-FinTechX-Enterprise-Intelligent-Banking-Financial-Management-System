"""Signed email verification challenge and confirmation service."""
from django.core.signing import BadSignature, SignatureExpired, TimestampSigner

from apps.accounts_auth.models import User
from apps.common.exceptions import ValidationDomainError

VERIFY_SALT = "fintechx-email-verify"


def generate_email_verification_token(user: User) -> str:
    """Sign a verification token bound to user ID and normalized email."""
    signer = TimestampSigner(salt=VERIFY_SALT)
    return signer.sign(f"{user.id}:{user.email.lower()}")


def verify_email_token(*, token: str, max_age_seconds: int = 86400) -> User:
    """Validate signed token and mark user email as verified."""
    signer = TimestampSigner(salt=VERIFY_SALT)
    try:
        raw = signer.unsign(token, max_age=max_age_seconds)
    except SignatureExpired:
        raise ValidationDomainError("Email verification link has expired.")
    except BadSignature:
        raise ValidationDomainError("Invalid email verification token.")

    user_id, email = raw.split(":", 1)
    user = User.objects.filter(pk=user_id, email=email).first()
    if not user:
        raise ValidationDomainError("User record for email verification was not found.")
    if not user.is_email_verified:
        user.is_email_verified = True
        user.save(update_fields=["is_email_verified", "updated_at"])
    return user
