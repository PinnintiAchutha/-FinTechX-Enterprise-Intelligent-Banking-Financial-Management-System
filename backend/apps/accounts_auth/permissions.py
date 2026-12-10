"""Role-Based Access Control (RBAC) permissions for FinTechX."""
from rest_framework.permissions import BasePermission

from .models import UserRole


class HasAnyRole(BasePermission):
    """Base permission checking membership in a set of UserRole values."""

    allowed_roles: tuple[str, ...] = ()

    def has_permission(self, request, view) -> bool:
        user = request.user
        if not user or not user.is_authenticated or not user.is_active:
            return False
        if user.is_superuser or user.role == UserRole.ADMIN:
            return True
        return user.role in self.allowed_roles


class IsAdminRole(HasAnyRole):
    allowed_roles = (UserRole.ADMIN,)


class IsEmployeeOrAbove(HasAnyRole):
    allowed_roles = (
        UserRole.EMPLOYEE,
        UserRole.BRANCH_MANAGER,
        UserRole.RISK_ANALYST,
        UserRole.ADMIN,
    )


class IsBranchManagerOrAdmin(HasAnyRole):
    allowed_roles = (UserRole.BRANCH_MANAGER, UserRole.ADMIN)


class IsRiskAnalystOrAdmin(HasAnyRole):
    allowed_roles = (UserRole.RISK_ANALYST, UserRole.ADMIN)


class IsStaffOperationsRole(HasAnyRole):
    allowed_roles = (UserRole.EMPLOYEE, UserRole.BRANCH_MANAGER, UserRole.ADMIN)


class IsOwnerOrBankStaff(BasePermission):
    """Allow customers to access only their own resources; staff roles can inspect."""

    staff_roles = {
        UserRole.EMPLOYEE,
        UserRole.BRANCH_MANAGER,
        UserRole.RISK_ANALYST,
        UserRole.ADMIN,
    }

    def has_permission(self, request, view) -> bool:
        return bool(request.user and request.user.is_authenticated and request.user.is_active)

    def has_object_permission(self, request, view, obj) -> bool:
        user = request.user
        if user.is_superuser or user.role in self.staff_roles:
            return True
        if hasattr(obj, "user_id") and obj.user_id == user.id:
            return True
        if hasattr(obj, "customer") and getattr(obj.customer, "user_id", None) == user.id:
            return True
        if hasattr(obj, "account") and getattr(obj.account.customer, "user_id", None) == user.id:
            return True
        if hasattr(obj, "id") and obj.id == user.id:
            return True
        return False
