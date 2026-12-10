"""Tests for Branch, Employee, Customer, and KYC verification workflows."""
import pytest
from apps.accounts_auth.models import UserRole
from apps.customers.models import DocumentType, KYCStatus


@pytest.mark.django_db
class TestOrganizationAndCustomers:
    def test_branch_create_requires_manager_or_admin(self, role_clients):
        cust_client, _ = role_clients[UserRole.CUSTOMER]
        emp_client, _ = role_clients[UserRole.EMPLOYEE]
        mgr_client, _ = role_clients[UserRole.BRANCH_MANAGER]

        payload = {
            "code": "TX-001",
            "name": "Austin Tech Branch",
            "city": "Austin",
            "state": "TX",
            "address": "200 Congress Ave",
            "ifsc_or_routing": "FXUSTX01",
        }
        assert cust_client.post("/api/v1/organization/branches/", payload, format="json").status_code == 403
        assert emp_client.post("/api/v1/organization/branches/", payload, format="json").status_code == 403
        res = mgr_client.post("/api/v1/organization/branches/", payload, format="json")
        assert res.status_code == 201
        assert res.data["code"] == "TX-001"

    def test_onboard_employee_workflow(self, role_clients, branch):
        admin_client, _ = role_clients[UserRole.ADMIN]
        res = admin_client.post(
            "/api/v1/organization/employees/onboard/",
            {
                "email": "newofficer@fintechx.test",
                "username": "new_officer",
                "password": "OfficerPass@2026!",
                "first_name": "Sam",
                "last_name": "Rivera",
                "role": UserRole.EMPLOYEE,
                "employee_code": "EMP-9090",
                "branch": str(branch.id),
                "department": "Lending",
                "designation": "Underwriter",
            },
            format="json",
        )
        assert res.status_code == 201
        assert res.data["employee_code"] == "EMP-9090"

    @pytest.mark.parametrize(
        "doc_type,doc_num,decision",
        [
            (DocumentType.PASSPORT, "US8829101", KYCStatus.VERIFIED),
            (DocumentType.NATIONAL_ID, "NID773210", KYCStatus.VERIFIED),
            (DocumentType.DRIVERS_LICENSE, "DL-99102", KYCStatus.REJECTED),
            (DocumentType.UTILITY_BILL, "UTIL88123", KYCStatus.VERIFIED),
        ],
    )
    def test_kyc_submit_and_review_lifecycle(self, role_clients, doc_type, doc_num, decision):
        cust_client, _ = role_clients[UserRole.CUSTOMER]
        emp_client, _ = role_clients[UserRole.EMPLOYEE]

        submit_res = cust_client.post(
            "/api/v1/customers/kyc/",
            {"document_type": doc_type, "document_number": doc_num, "issuing_country": "United States"},
            format="json",
        )
        assert submit_res.status_code == 201
        doc_id = submit_res.data["id"]
        assert submit_res.data["masked_document_number"].endswith(doc_num[-4:])

        # Customer cannot self-approve KYC
        self_review = cust_client.post(
            f"/api/v1/customers/kyc/{doc_id}/review/", {"decision": decision}, format="json"
        )
        assert self_review.status_code == 403

        review_res = emp_client.post(
            f"/api/v1/customers/kyc/{doc_id}/review/",
            {"decision": decision, "notes": "Reviewed in automated test", "risk_tier": "LOW"},
            format="json",
        )
        assert review_res.status_code == 200
        assert review_res.data["verification_status"] == decision
