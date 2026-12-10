"""Beneficiary routing and internal account verification simulation."""
from apps.banking.models import AccountStatus, BankAccount
from apps.common.validators import validate_ifsc_or_routing
from apps.transfers.models import Beneficiary


def verify_beneficiary_routing(beneficiary: Beneficiary) -> dict:
    """Verify routing format and check internal FinTechX account status if internal."""
    normalized_routing = validate_ifsc_or_routing(beneficiary.ifsc_or_routing)
    internal_acc = BankAccount.objects.filter(account_number=beneficiary.account_number).first()
    verified = True
    if internal_acc:
        verified = internal_acc.status == AccountStatus.ACTIVE
        beneficiary.is_internal = True
    beneficiary.ifsc_or_routing = normalized_routing
    beneficiary.is_verified = verified
    beneficiary.save(update_fields=["ifsc_or_routing", "is_internal", "is_verified", "updated_at"])
    return {"beneficiary_id": str(beneficiary.id), "is_verified": verified, "is_internal": beneficiary.is_internal}
