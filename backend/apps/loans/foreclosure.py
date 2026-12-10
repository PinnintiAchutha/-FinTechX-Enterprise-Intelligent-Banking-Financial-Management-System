"""Atomic full loan foreclosure and early payoff engine."""
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.banking.models import BankAccount
from apps.common.exceptions import InsufficientFundsError, ValidationDomainError
from apps.common.money import ZERO, to_decimal
from apps.common.utils import generate_reference
from apps.ledger.models import EntrySide
from apps.ledger.services import JournalLeg, LedgerService
from apps.loans.models import EMISchedule, EMIStatus, Loan, LoanStatus
from apps.transfers.models import Transaction, TransactionStatus, TransactionType


@transaction.atomic
def foreclose_active_loan(
    *, loan: Loan, source_account: BankAccount, foreclosure_fee_percent: Decimal = Decimal("1.50"), actor=None
) -> dict:
    """Pay off entire outstanding loan principal plus fee and close remaining EMIs."""
    locked_loan = Loan.objects.select_for_update().get(pk=loan.pk)
    if locked_loan.status != LoanStatus.ACTIVE:
        raise ValidationDomainError("Only active loans can be foreclosed.")

    principal = locked_loan.outstanding_principal
    fee = to_decimal(principal * (foreclosure_fee_percent / Decimal("100")))
    total_payoff = to_decimal(principal + fee)

    acc = BankAccount.objects.select_for_update().get(pk=source_account.pk)
    if acc.available_balance < total_payoff:
        raise InsufficientFundsError()

    acc.balance = to_decimal(acc.balance - total_payoff)
    acc.save(update_fields=["balance", "updated_at"])

    ref = generate_reference("LFC", 8)
    Transaction.objects.create(
        reference=ref,
        account=acc,
        transaction_type=TransactionType.EMI_PAYMENT,
        amount=total_payoff,
        balance_after=acc.balance,
        status=TransactionStatus.COMPLETED,
        description=f"Loan foreclosure {locked_loan.loan_number}",
    )
    LedgerService.post_journal(
        event_type="LOAN_FORECLOSURE",
        description=f"Foreclosure {locked_loan.loan_number}",
        related_reference=ref,
        created_by=actor,
        legs=[
            JournalLeg("2000-CUSTOMER-DEPOSITS", EntrySide.DEBIT, total_payoff, ref),
            JournalLeg("1200-LOAN-RECEIVABLE", EntrySide.CREDIT, principal, ref),
            JournalLeg("4100-FEE-INCOME", EntrySide.CREDIT, fee, ref),
        ],
    )

    EMISchedule.objects.filter(
        loan=locked_loan, status__in=[EMIStatus.UPCOMING, EMIStatus.OVERDUE]
    ).update(status=EMIStatus.PAID, paid_at=timezone.now(), transaction_reference=ref)

    locked_loan.outstanding_principal = ZERO
    locked_loan.status = LoanStatus.PAID_OFF
    locked_loan.next_due_date = None
    locked_loan.save(update_fields=["outstanding_principal", "status", "next_due_date", "updated_at"])
    return {"principal_paid": principal, "fee": fee, "total_payoff": total_payoff, "reference": ref}
