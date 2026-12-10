"""Tests for Authentication, JWT, Lockout, MFA, and RBAC across all 5 banking roles."""
import pytest
from apps.accounts_auth.models import User, UserRole
from apps.accounts_auth.services import MAX_FAILED_LOGIN_ATTEMPTS, AuthService


@pytest.mark.django_db
class TestAuthenticationLifecycle:
    def test_register_customer_creates_user_and_profile(self, api_client):
        res = api_client.post(
            "/api/v1/auth/register/",
            {
                "email": "newcust@fintechx.test",
                "username": "newcust",
                "password": "StrongPassword@2026",
                "first_name": "Nina",
                "last_name": "Patel",
            },
            format="json",
        )
        assert res.status_code == 201
        assert res.data["user"]["role"] == UserRole.CUSTOMER
        assert "access" in res.data["tokens"]
        user = User.objects.get(email="newcust@fintechx.test")
        assert hasattr(user, "customer_profile")

    def test_register_duplicate_email_fails(self, api_client, customer_user):
        res = api_client.post(
            "/api/v1/auth/register/",
            {
                "email": customer_user.email,
                "username": "unique_user_99",
                "password": "StrongPassword@2026",
                "first_name": "A",
                "last_name": "B",
            },
            format="json",
        )
        assert res.status_code == 400

    def test_register_weak_password_rejected(self, api_client):
        res = api_client.post(
            "/api/v1/auth/register/",
            {
                "email": "weak@fintechx.test",
                "username": "weakuser",
                "password": "123",
                "first_name": "A",
                "last_name": "B",
            },
            format="json",
        )
        assert res.status_code == 400

    def test_login_success_and_me_endpoint(self, api_client, customer_user):
        res = api_client.post(
            "/api/v1/auth/login/",
            {"email": customer_user.email, "password": "TestPass@2026!"},
            format="json",
        )
        assert res.status_code == 200
        token = res.data["tokens"]["access"]
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        me = api_client.get("/api/v1/auth/me/")
        assert me.status_code == 200
        assert me.data["email"] == customer_user.email

    def test_login_lockout_after_repeated_failures(self, api_client, customer_user):
        for _ in range(MAX_FAILED_LOGIN_ATTEMPTS):
            res = api_client.post(
                "/api/v1/auth/login/",
                {"email": customer_user.email, "password": "WrongPassword!"},
                format="json",
            )
            assert res.status_code == 400
        locked_res = api_client.post(
            "/api/v1/auth/login/",
            {"email": customer_user.email, "password": "TestPass@2026!"},
            format="json",
        )
        assert locked_res.status_code == 400
        assert "locked" in str(locked_res.data).lower()

    def test_mfa_challenge_and_verify_flow(self, api_client, customer_user):
        customer_user.mfa_enabled = True
        customer_user.save(update_fields=["mfa_enabled"])

        step1 = api_client.post(
            "/api/v1/auth/login/",
            {"email": customer_user.email, "password": "TestPass@2026!"},
            format="json",
        )
        assert step1.status_code == 202
        assert step1.data["mfa_required"] is True
        otp = step1.data["simulated_otp_preview"]

        bad = api_client.post(
            "/api/v1/auth/login/",
            {"email": customer_user.email, "password": "TestPass@2026!", "mfa_code": "000000"},
            format="json",
        )
        assert bad.status_code == 400

        step2 = api_client.post(
            "/api/v1/auth/login/",
            {"email": customer_user.email, "password": "TestPass@2026!", "mfa_code": otp},
            format="json",
        )
        assert step2.status_code == 200
        assert "access" in step2.data["tokens"]

    def test_change_password_and_profile_update(self, role_clients):
        client, user = role_clients[UserRole.CUSTOMER]
        patch_res = client.patch(
            "/api/v1/auth/me/",
            {"preferred_theme": "light", "phone_number": "+1-555-9999"},
            format="json",
        )
        assert patch_res.status_code == 200
        assert patch_res.data["preferred_theme"] == "light"

        pw_res = client.post(
            "/api/v1/auth/change-password/",
            {"current_password": "TestPass@2026!", "new_password": "NewStrongPass@2026!"},
            format="json",
        )
        assert pw_res.status_code == 200
        user.refresh_from_db()
        assert user.check_password("NewStrongPass@2026!")

    def test_token_refresh_and_logout(self, api_client, customer_user):
        tokens = AuthService.issue_tokens(customer_user)
        ref_res = api_client.post(
            "/api/v1/auth/refresh/", {"refresh": tokens["refresh"]}, format="json"
        )
        assert ref_res.status_code == 200
        assert "access" in ref_res.data

        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {ref_res.data['access']}")
        out = api_client.post(
            "/api/v1/auth/logout/", {"refresh": ref_res.data.get("refresh", tokens["refresh"])}, format="json"
        )
        assert out.status_code == 200


@pytest.mark.django_db
@pytest.mark.parametrize(
    "endpoint,allowed_roles",
    [
        ("/api/v1/auth/users/", {UserRole.ADMIN}),
        ("/api/v1/analytics/admin/", {UserRole.ADMIN}),
        ("/api/v1/analytics/risk-analyst/", {UserRole.RISK_ANALYST, UserRole.ADMIN}),
        ("/api/v1/analytics/branch-manager/", {UserRole.BRANCH_MANAGER, UserRole.ADMIN}),
        (
            "/api/v1/analytics/employee/",
            {UserRole.EMPLOYEE, UserRole.BRANCH_MANAGER, UserRole.RISK_ANALYST, UserRole.ADMIN},
        ),
        (
            "/api/v1/ledger/accounts/",
            {UserRole.EMPLOYEE, UserRole.BRANCH_MANAGER, UserRole.RISK_ANALYST, UserRole.ADMIN},
        ),
        (
            "/api/v1/operations/audit-logs/",
            {UserRole.EMPLOYEE, UserRole.BRANCH_MANAGER, UserRole.RISK_ANALYST, UserRole.ADMIN},
        ),
        (
            "/api/v1/risk/compliance/",
            {UserRole.EMPLOYEE, UserRole.BRANCH_MANAGER, UserRole.RISK_ANALYST, UserRole.ADMIN},
        ),
    ],
)
@pytest.mark.parametrize(
    "role",
    [
        UserRole.CUSTOMER,
        UserRole.EMPLOYEE,
        UserRole.BRANCH_MANAGER,
        UserRole.RISK_ANALYST,
        UserRole.ADMIN,
    ],
)
def test_rbac_endpoint_matrix(role_clients, endpoint, allowed_roles, role):
    client, _ = role_clients[role]
    res = client.get(endpoint)
    if role in allowed_roles:
        assert res.status_code == 200
    else:
        assert res.status_code == 403
