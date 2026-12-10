"""Double-entry accounting service enforcing Debit == Credit invariants."""
from dataclasses import dataclass
from decimal import Decimal

from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from apps.common.exceptions import LedgerImbalanceError
from apps.common.money import ZERO, to_decimal
from apps.common.utils import generate_reference

from .models import (
    EntrySide,
    LedgerAccount,
    LedgerAccountCategory,
    LedgerEntry,
    LedgerJournal,
    ReconciliationRecord,
    ReconciliationStatus,
)

DEFAULT_CHART_OF_ACCOUNTS = [
    ("1000-CASH-VAULT", "Cash & Settlement Vault", LedgerAccountCategory.ASSET),
    ("1200-LOAN-RECEIVABLE", "Loans Receivable", LedgerAccountCategory.ASSET),
    ("2000-CUSTOMER-DEPOSITS", "Customer Deposits Liability", LedgerAccountCategory.LIABILITY),
    ("2100-PAYMENT-CLEARING", "Payment Gateway Clearing", LedgerAccountCategory.LIABILITY),
    ("2200-REFUND-PAYABLE", "Merchant Refund Payable", LedgerAccountCategory.LIABILITY),
    ("4000-INTEREST-INCOME", "Loan Interest Income", LedgerAccountCategory.REVENUE),
    ("4100-FEE-INCOME", "Banking & Card Fee Income", LedgerAccountCategory.REVENUE),
    ("5000-INTEREST-EXPENSE", "Deposit Interest Expense", LedgerAccountCategory.EXPENSE),
]


@dataclass(frozen=True)
class JournalLeg:
    account_code: str
    side: str
    amount: Decimal
    memo: str = ""


class LedgerService:
    """Manages Chart of Accounts and strictly balanced double-entry journals."""

    @staticmethod
    def ensure_chart_of_accounts() -> None:
        for code, name, category in DEFAULT_CHART_OF_ACCOUNTS:
            LedgerAccount.objects.get_or_create(
                code=code,
                defaults={"name": name, "category": category, "is_system": True},
            )

    @staticmethod
    @transaction.atomic
    def post_journal(
        *,
        event_type: str,
        description: str,
        legs: list[JournalLeg],
        related_reference: str = "",
        created_by=None,
    ) -> LedgerJournal:
        if len(legs) < 2:
            raise LedgerImbalanceError("A double-entry journal requires at least two legs.")

        LedgerService.ensure_chart_of_accounts()

        total_debits = ZERO
        total_credits = ZERO
        for leg in legs:
            amt = to_decimal(leg.amount)
            if amt <= ZERO:
                raise LedgerImbalanceError("Ledger entry amounts must be strictly positive.")
            if leg.side == EntrySide.DEBIT:
                total_debits += amt
            elif leg.side == EntrySide.CREDIT:
                total_credits += amt
            else:
                raise LedgerImbalanceError(f"Unsupported ledger side: {leg.side}")

        if total_debits != total_credits:
            raise LedgerImbalanceError(
                f"Unbalanced journal ({event_type}): debits={total_debits} credits={total_credits}"
            )

        journal = LedgerJournal.objects.create(
            journal_reference=generate_reference("JRN", 10),
            event_type=event_type,
            description=description[:255],
            total_amount=total_debits,
            related_reference=related_reference,
            created_by=created_by,
        )

        account_codes = sorted({leg.account_code for leg in legs})
        accounts = {
            acc.code: acc
            for acc in LedgerAccount.objects.select_for_update().filter(code__in=account_codes)
        }

        for leg in legs:
            acc = accounts.get(leg.account_code)
            if acc is None:
                raise LedgerImbalanceError(f"Unknown ledger account code: {leg.account_code}")
            amt = to_decimal(leg.amount)
            LedgerEntry.objects.create(
                journal=journal,
                ledger_account=acc,
                side=leg.side,
                amount=amt,
                memo=leg.memo[:255],
            )
            # Assets & Expenses increase with Debit; Liabilities, Equity & Revenue increase with Credit
            debit_normal = acc.category in {
                LedgerAccountCategory.ASSET,
                LedgerAccountCategory.EXPENSE,
            }
            if (leg.side == EntrySide.DEBIT and debit_normal) or (
                leg.side == EntrySide.CREDIT and not debit_normal
            ):
                acc.balance = to_decimal(acc.balance + amt)
            else:
                acc.balance = to_decimal(acc.balance - amt)
            acc.save(update_fields=["balance", "updated_at"])

        return journal


class ReconciliationService:
    """Performs automated general-ledger vs customer sub-ledger reconciliation."""

    @staticmethod
    @transaction.atomic
    def run_reconciliation(*, triggered_by=None, notes: str = "") -> ReconciliationRecord:
        from apps.banking.models import BankAccount

        LedgerService.ensure_chart_of_accounts()
        total_debits = (
            LedgerEntry.objects.filter(side=EntrySide.DEBIT).aggregate(total=Sum("amount"))["total"]
            or ZERO
        )
        total_credits = (
            LedgerEntry.objects.filter(side=EntrySide.CREDIT).aggregate(total=Sum("amount"))[
                "total"
            ]
            or ZERO
        )
        customer_subledger_total = (
            BankAccount.objects.aggregate(total=Sum("balance"))["total"] or ZERO
        )
        gl_deposits_acc = LedgerAccount.objects.get(code="2000-CUSTOMER-DEPOSITS")
        gl_deposits_total = to_decimal(gl_deposits_acc.balance)

        trial_diff = abs(to_decimal(total_debits) - to_decimal(total_credits))
        subledger_diff = abs(to_decimal(customer_subledger_total) - gl_deposits_total)
        variance = to_decimal(trial_diff + subledger_diff)

        status = (
            ReconciliationStatus.MATCHED
            if variance == ZERO
            else ReconciliationStatus.DISCREPANCY
        )
        return ReconciliationRecord.objects.create(
            run_reference=generate_reference("REC", 8),
            reconciliation_date=timezone.now().date(),
            total_debits=to_decimal(total_debits),
            total_credits=to_decimal(total_credits),
            customer_subledger_total=to_decimal(customer_subledger_total),
            gl_deposits_total=gl_deposits_total,
            variance_amount=variance,
            status=status,
            notes=notes or ("Balanced trial and sub-ledger." if variance == ZERO else "Variance found."),
            triggered_by=triggered_by,
        )
