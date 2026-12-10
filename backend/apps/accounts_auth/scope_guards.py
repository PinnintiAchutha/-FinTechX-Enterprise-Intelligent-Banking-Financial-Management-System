"""Centralized queryset tenant/customer isolation helpers."""
from django.db.models import QuerySet

from apps.accounts_auth.models import User, UserRole

STAFF_VIEW_ROLES = {
    UserRole.EMPLOYEE,
    UserRole.BRANCH_MANAGER,
    UserRole.RISK_ANALYST,
    UserRole.ADMIN,
}


def scope_queryset_to_user(queryset: QuerySet, user: User, customer_field: str = "customer__user") -> QuerySet:
    """Restrict queryset to user's records unless user holds a staff role."""
    if not user or not user.is_authenticated:
        return queryset.none()
    if user.is_superuser or user.role in STAFF_VIEW_ROLES:
        return queryset
    return queryset.filter(**{customer_field: user})
