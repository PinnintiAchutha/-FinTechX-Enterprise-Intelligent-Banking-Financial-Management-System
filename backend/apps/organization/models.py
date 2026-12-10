"""Models for Bank Branches and Employees."""
from django.conf import settings
from django.db import models

from apps.common.models import UUIDTimeStampedModel


class Branch(UUIDTimeStampedModel):
    """Represents a simulated regional bank branch."""

    code = models.CharField(max_length=20, unique=True, db_index=True)
    name = models.CharField(max_length=120)
    city = models.CharField(max_length=80)
    state = models.CharField(max_length=80)
    country = models.CharField(max_length=80, default="United States")
    address = models.TextField()
    phone = models.CharField(max_length=24, blank=True, default="")
    ifsc_or_routing = models.CharField(max_length=24, unique=True)
    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="managed_branches",
    )
    is_active = models.BooleanField(default=True)
    monthly_target_volume = models.DecimalField(max_digits=16, decimal_places=2, default="1000000.00")

    class Meta:
        ordering = ["code"]

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


class Employee(UUIDTimeStampedModel):
    """Represents a bank staff member assigned to a branch."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="employee_profile",
    )
    employee_code = models.CharField(max_length=24, unique=True, db_index=True)
    branch = models.ForeignKey(
        Branch,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="employees",
    )
    department = models.CharField(max_length=80, default="Retail Banking")
    designation = models.CharField(max_length=80, default="Relationship Officer")
    hire_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["employee_code"]

    def __str__(self) -> str:
        return f"{self.employee_code} ({self.user.full_name})"
