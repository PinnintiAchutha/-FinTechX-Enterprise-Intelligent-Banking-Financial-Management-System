"""Tests for beneficiary routing verification (PR 052)."""
import pytest
from apps.transfers.services import BeneficiaryService
from apps.transfers.verification import verify_beneficiary_routing


@pytest.mark.django_db
def test_verify_beneficiary_routing(customer_profile, second_customer_account):
    ben = BeneficiaryService.add_beneficiary(
        customer=customer_profile,
        nickname="Checking",
        account_number=second_customer_account.account_number,
        bank_name="FinTechX",
        ifsc="fxus0001",
    )
    res = verify_beneficiary_routing(ben)
    assert res["is_verified"] is True
    assert res["is_internal"] is True
    ben.refresh_from_db()
    assert ben.ifsc_or_routing == "FXUS0001"
