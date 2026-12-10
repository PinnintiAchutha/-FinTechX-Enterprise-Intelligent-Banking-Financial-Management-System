"""Custom User, Role, and Simulated MFA models for FinTechX."""
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils import timezone

from apps.common.models import UUIDTimeStampedModel

from .managers import UserManager


class UserRole(models.TextChoices):
    CUSTOMER = "CUSTOMER", "Customer"
    EMPLOYEE = "EMPLOYEE", "Bank Employee"
    BRANCH_MANAGER = "BRANCH_MANAGER", "Branch Manager"
    RISK_ANALYST = "RISK_ANALYST", "Risk Analyst"
    ADMIN = "ADMIN", "System Administrator"


class User(AbstractBaseUser, PermissionsMixin, UUIDTimeStampedModel):
    """Enterprise FinTechX user supporting 5 distinct banking roles."""

    email = models.EmailField(unique=True, db_index=True)
    username = models.CharField(max_length=64, unique=True, db_index=True)
    first_name = models.CharField(max_length=80)
    last_name = models.CharField(max_length=80)
    phone_number = models.CharField(max_length=24, blank=True, default="")
    role = models.CharField(
        max_length=24,
        choices=UserRole.choices,
        default=UserRole.CUSTOMER,
        db_index=True,
    )
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_email_verified = models.BooleanField(default=False)
    mfa_enabled = models.BooleanField(default=False)
    preferred_theme = models.CharField(max_length=10, default="dark")
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    failed_login_attempts = models.PositiveIntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username", "first_name", "last_name"]

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["role", "is_active"]),
        ]

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def is_locked(self) -> bool:
        return bool(self.locked_until and self.locked_until > timezone.now())

    def __str__(self) -> str:
        return f"{self.email} ({self.role})"


class MFAChallenge(UUIDTimeStampedModel):
    """Simulated TOTP/OTP challenge stored locally without external SMS/email providers."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="mfa_challenges")
    code = models.CharField(max_length=6)
    purpose = models.CharField(max_length=32, default="LOGIN")
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def is_valid(self) -> bool:
        return not self.is_used and self.expires_at > timezone.now()
