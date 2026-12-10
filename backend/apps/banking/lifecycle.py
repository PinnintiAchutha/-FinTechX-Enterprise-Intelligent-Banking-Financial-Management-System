"""Bank account lifecycle closure service with balance and loan safety checks."""
from django.db import transaction

from apps.banking.models import AccountStatus, BankAccount
from apps.common.exceptions import ValidationDomainError
from apps.common.money import ZERO
from apps.loans.models import Loan, LoanStatus
from apps.operations.services import AuditService


@transaction.atomic
def close_bank_account(*, account: BankAccount, actor, reason: str = "Customer requested closure") -> BankAccount:
    """Close a bank account only when balance is zero and no active loans reference it."""
    locked = BankAccount.objects.select_for_update().get(pk=account.pk)
    if locked.status == AccountStatus.CLOSED:
        raise ValidationDomainError("Account is already closed.")
    if locked.balance != ZERO:
        raise ValidationDomainError("Account balance must be $0.00 before closing.")
    if Loan.objects.filter(disbursement_account=locked, status=LoanStatus.ACTIVE).exists():
        raise ValidationDomainError("Cannot close account linked to an active loan.")

    locked.status = AccountStatus.CLOSED
    locked.frozen_reason = reason[:255]
    locked.save(update_fields=["status", "frozen_reason", "updated_at"])
    AuditService.log(
        actor=actor,
        action="BANK_ACCOUNT_CLOSED",
        resource_type="BankAccount",
        resource_id=str(locked.id),
        metadata={"reason": reason},
    )
    return locked
