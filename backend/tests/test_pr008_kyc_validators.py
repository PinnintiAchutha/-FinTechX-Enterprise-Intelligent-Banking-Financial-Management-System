"""Tests for KYC document format and expiry validation (PR 008)."""
from datetime import date, timedelta

import pytest
from apps.common.exceptions import ValidationDomainError
from apps.customers.validators import validate_kyc_document_submission


def test_kyc_document_validators():
    future = date.today() + timedelta(days=365)
    past = date.today() - timedelta(days=1)
    assert (
        validate_kyc_document_submission(
            document_type="PASSPORT", document_number=" us9823412 ", expiry_date=future
        )
        == "US9823412"
    )
    with pytest.raises(ValidationDomainError):
        validate_kyc_document_submission(
            document_type="PASSPORT", document_number="US9823412", expiry_date=past
        )
    with pytest.raises(ValidationDomainError):
        validate_kyc_document_submission(
            document_type="PASSPORT", document_number="12", expiry_date=future
        )
