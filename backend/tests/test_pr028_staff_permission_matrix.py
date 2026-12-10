"""Staff RBAC boundary tests across customer, employee, manager, analyst, and admin actions (PR 028)."""
import pytest
from apps.accounts_auth.models import UserRole


@pytest.mark.django_db
@pytest.mark.parametrize(
    "role,can_generate_compliance,can_access_admin_users",
    [
        (UserRole.CUSTOMER, False, False),
        (UserRole.EMPLOYEE, True, False),
        (UserRole.BRANCH_MANAGER, True, False),
        (UserRole.RISK_ANALYST, True, False),
        (UserRole.ADMIN, True, True),
    ],
)
def test_staff_action_boundaries(role_clients, role, can_generate_compliance, can_access_admin_users):
    client, _ = role_clients[role]
    comp = client.post("/api/v1/risk/compliance/generate/", {"report_type": "AML_SUMMARY"}, format="json")
    assert (comp.status_code == 201) is can_generate_compliance

    users = client.get("/api/v1/auth/users/")
    assert (users.status_code == 200) is can_access_admin_users
