"""Strict format and expiry validators for simulated KYC identity documents."""
import re
from datetime import date

from apps.common.exceptions import ValidationDomainError

DOC_PATTERNS = {
    "PASSPORT": re.compile(r"^[A-Z0-9]{6,12}$"),
    "NATIONAL_ID": re.compile(r"^[A-Z0-9\-]{6,20}$"),
    "DRIVERS_LICENSE": re.compile(r"^[A-Z0-9\-]{5,18}$"),
    "UTILITY_BILL": re.compile(r"^[A-Z0-9\-]{5,24}$"),
}


def validate_kyc_document_submission(
    *, document_type: str, document_number: str, expiry_date: date | None, today: date | None = None
) -> str:
    """Validate document number format by type and reject expired documents."""
    normalized = (document_number or "").strip().upper()
    pattern = DOC_PATTERNS.get(document_type)
    if pattern is None:
        raise ValidationDomainError(f"Unsupported KYC document type: {document_type}")
    if not pattern.match(normalized):
        raise ValidationDomainError(f"Document number does not match {document_type} format.")
    ref_date = today or date.today()
    if expiry_date is not None and expiry_date <= ref_date:
        raise ValidationDomainError("KYC identity document is expired.")
    return normalized
