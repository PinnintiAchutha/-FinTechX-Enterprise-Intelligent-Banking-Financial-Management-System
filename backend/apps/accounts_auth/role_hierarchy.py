"""Explicit RBAC role hierarchy and capability matrix helpers."""
from apps.accounts_auth.models import UserRole

ROLE_RANK = {
    UserRole.CUSTOMER: 10,
    UserRole.EMPLOYEE: 20,
    UserRole.RISK_ANALYST: 30,
    UserRole.BRANCH_MANAGER: 40,
    UserRole.ADMIN: 100,
}

ROLE_CAPABILITIES = {
    UserRole.CUSTOMER: {"accounts:own", "transfers:own", "loans:apply", "cards:own", "support:own"},
    UserRole.EMPLOYEE: {"kyc:review", "loans:decide", "accounts:freeze", "support:resolve"},
    UserRole.RISK_ANALYST: {"fraud:resolve", "risk:assess", "compliance:generate", "audit:read"},
    UserRole.BRANCH_MANAGER: {"branches:manage", "employees:onboard", "kyc:review", "loans:decide"},
    UserRole.ADMIN: {"*"},
}


def has_minimum_role(user_role: str, required_role: str) -> bool:
    return ROLE_RANK.get(user_role, 0) >= ROLE_RANK.get(required_role, 999)


def role_has_capability(user_role: str, capability: str) -> bool:
    caps = ROLE_CAPABILITIES.get(user_role, set())
    return "*" in caps or capability in caps


def can_assign_role(*, actor_role: str, target_role: str) -> bool:
    """Only ADMIN can assign ADMIN or RISK_ANALYST; BRANCH_MANAGER can assign EMPLOYEE."""
    if actor_role == UserRole.ADMIN:
        return target_role in UserRole.values
    if actor_role == UserRole.BRANCH_MANAGER:
        return target_role == UserRole.EMPLOYEE
    return False
