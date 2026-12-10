"""Tests for RBAC role hierarchy and capability checks (PR 018)."""
from apps.accounts_auth.models import UserRole
from apps.accounts_auth.role_hierarchy import (
    can_assign_role,
    has_minimum_role,
    role_has_capability,
)


def test_role_hierarchy_and_capabilities():
    assert has_minimum_role(UserRole.ADMIN, UserRole.BRANCH_MANAGER)
    assert not has_minimum_role(UserRole.CUSTOMER, UserRole.EMPLOYEE)
    assert role_has_capability(UserRole.RISK_ANALYST, "fraud:resolve")
    assert not role_has_capability(UserRole.CUSTOMER, "fraud:resolve")
    assert role_has_capability(UserRole.ADMIN, "anything:goes")
    assert can_assign_role(actor_role=UserRole.BRANCH_MANAGER, target_role=UserRole.EMPLOYEE)
    assert not can_assign_role(actor_role=UserRole.BRANCH_MANAGER, target_role=UserRole.ADMIN)
