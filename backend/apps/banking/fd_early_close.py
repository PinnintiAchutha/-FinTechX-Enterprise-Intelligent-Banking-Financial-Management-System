"""Premature Fixed Deposit closure service with penalty calculation."""
from decimal import Decimal

from django.db import transaction

from apps.banking.models import AccountStatus, AccountType, BankAccount
from apps.common.exceptions import ValidationDomainError
from apps.common.money import ZERO, to_decimal
from apps.common.utils import generate_reference
from apps.transfers.models import Transaction, TransactionStatus, TransactionType


@transaction.atomic
def close_fixed_deposit_early(*, fd_account: BankAccount, penalty_percent: Decimal = Decimal("1.00")) -> dict:
    """Liquidate a Fixed Deposit back to its source account after applying early exit penalty."""
    locked_fd = BankAccount.objects.select_for_update().get(pk=fd_account.pk)
    if locked_fd.account_type != AccountType.FIXED_DEPOSIT:
        raise ValidationDomainError("Account is not a Fixed Deposit.")
    if locked_fd.status != AccountStatus.ACTIVE:
        raise ValidationDomainError("Fixed Deposit is not active.")
    detail = locked_fd.fixed_deposit_detail
    if not detail.source_account_id:
        raise ValidationDomainError("No linked payout account on Fixed Deposit.")

    src = BankAccount.objects.select_for_update().get(pk=detail.source_account_id)
    principal = locked_fd.balance
    penalty = to_decimal(principal * (penalty_percent / Decimal("100")))
    payout = to_decimal(max(ZERO, principal - penalty))

    locked_fd.balance = ZERO
    locked_fd.status = AccountStatus.CLOSED
    locked_fd.save(update_fields=["balance", "status", "updated_at"])

    src.balance = to_decimal(src.balance + payout)
    src.save(update_fields=["balance", "updated_at"])

    ref = generate_reference("FDE", 8)
    Transaction.objects.create(
        reference=ref,
        account=src,
        counterparty_account=locked_fd,
        transaction_type=TransactionType.TRANSFER_IN,
        amount=payout,
        balance_after=src.balance,
        status=TransactionStatus.COMPLETED,
        description=f"Early FD liquidation {locked_fd.account_number} (penalty ${penalty})",
    )
    return {"payout": payout, "penalty": penalty, "reference": ref}
