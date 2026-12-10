"""Authentication, JWT issuance, lockout protection, and simulated MFA services."""
from datetime import timedelta
import secrets

from django.contrib.auth import authenticate
from django.db import transaction
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken

from apps.common.exceptions import ValidationDomainError

from .models import MFAChallenge, User, UserRole

MAX_FAILED_LOGIN_ATTEMPTS = 5
LOCKOUT_MINUTES = 15


class AuthService:
    """Handles registration, authentication, lockout, password management, and MFA."""

    @staticmethod
    @transaction.atomic
    def register_user(
        *,
        email: str,
        username: str,
        password: str,
        first_name: str,
        last_name: str,
        phone_number: str = "",
        role: str = UserRole.CUSTOMER,
    ) -> User:
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationDomainError("A user with this email already exists.")
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationDomainError("A user with this username already exists.")

        user = User.objects.create_user(
            email=email,
            username=username,
            password=password,
            first_name=first_name,
            last_name=last_name,
            phone_number=phone_number,
            role=role,
            is_staff=role in {UserRole.ADMIN, UserRole.BRANCH_MANAGER},
        )
        if role == UserRole.CUSTOMER:
            from apps.customers.services import CustomerService

            CustomerService.ensure_profile_for_user(user=user)
        return user

    @staticmethod
    def authenticate_user(*, email: str, password: str, ip_address: str | None = None) -> User:
        normalized = email.strip().lower()
        existing = User.objects.filter(email=normalized).first()
        if existing and existing.is_locked:
            raise ValidationDomainError(
                "Account temporarily locked due to repeated failed login attempts."
            )

        user = authenticate(email=normalized, password=password)
        if user is None:
            if existing:
                existing.failed_login_attempts += 1
                if existing.failed_login_attempts >= MAX_FAILED_LOGIN_ATTEMPTS:
                    existing.locked_until = timezone.now() + timedelta(minutes=LOCKOUT_MINUTES)
                existing.save(update_fields=["failed_login_attempts", "locked_until", "updated_at"])
            raise ValidationDomainError("Invalid email or password.")

        if not user.is_active:
            raise ValidationDomainError("User account is deactivated.")

        user.failed_login_attempts = 0
        user.locked_until = None
        if ip_address:
            user.last_login_ip = ip_address
        user.save(
            update_fields=["failed_login_attempts", "locked_until", "last_login_ip", "updated_at"]
        )
        return user

    @staticmethod
    def issue_tokens(user: User) -> dict[str, str]:
        refresh = RefreshToken.for_user(user)
        refresh["role"] = user.role
        refresh["email"] = user.email
        return {
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        }

    @staticmethod
    def create_mfa_challenge(user: User, purpose: str = "LOGIN") -> MFAChallenge:
        code = f"{secrets.randbelow(1000000):06d}"
        return MFAChallenge.objects.create(
            user=user,
            code=code,
            purpose=purpose,
            expires_at=timezone.now() + timedelta(minutes=10),
        )

    @staticmethod
    def verify_mfa_challenge(user: User, code: str, purpose: str = "LOGIN") -> bool:
        challenge = (
            MFAChallenge.objects.filter(user=user, purpose=purpose, is_used=False)
            .order_by("-created_at")
            .first()
        )
        if not challenge or not challenge.is_valid() or challenge.code != code:
            raise ValidationDomainError("Invalid or expired MFA verification code.")
        challenge.is_used = True
        challenge.save(update_fields=["is_used", "updated_at"])
        return True
