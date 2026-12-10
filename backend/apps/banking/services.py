"""Core banking services: account opening, deposits, withdrawals, FD, RD, and statements."""
import io
import secrets
from datetime import date, timedelta
from decimal import Decimal

from django.db import transaction
from django.utils import timezone
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from apps.common.exceptions import (
    AccountFrozenError,
    InsufficientFundsError,
    ValidationDomainError,
)
from apps.common.money import ZERO, ensure_positive_amount, to_decimal
from apps.common.utils import generate_reference
from apps.customers.models import Customer
from apps.ledger.models import EntrySide
from apps.ledger.services import JournalLeg, LedgerService
from apps.operations.models import NotificationCategory
from apps.operations.services import NotificationService

from .models import (
    AccountStatement,
    AccountStatus,
    AccountType,
    BankAccount,
    FixedDepositDetail,
    RecurringDepositDetail,
)

ACCOUNT_DEFAULTS = {
    AccountType.SAVINGS: {
        "interest_rate": Decimal("3.75"),
        "overdraft_limit": Decimal("0.00"),
        "daily_transfer_limit": Decimal("25000.00"),
    },
    AccountType.CURRENT: {
        "interest_rate": Decimal("0.50"),
        "overdraft_limit": Decimal("5000.00"),
        "daily_transfer_limit": Decimal("250000.00"),
    },
    AccountType.FIXED_DEPOSIT: {
        "interest_rate": Decimal("6.85"),
        "overdraft_limit": Decimal("0.00"),
        "daily_transfer_limit": Decimal("0.00"),
    },
    AccountType.RECURRING_DEPOSIT: {
        "interest_rate": Decimal("6.25"),
        "overdraft_limit": Decimal("0.00"),
        "daily_transfer_limit": Decimal("0.00"),
    },
}


def generate_account_number(account_type: str) -> str:
    prefix_map = {
        AccountType.SAVINGS: "10",
        AccountType.CURRENT: "20",
        AccountType.FIXED_DEPOSIT: "30",
        AccountType.RECURRING_DEPOSIT: "40",
    }
    prefix = prefix_map.get(account_type, "90")
    digits = "".join(str(secrets.randbelow(10)) for _ in range(10))
    return f"FX{prefix}{digits}"


def compute_fd_maturity(principal: Decimal, annual_rate: Decimal, tenure_months: int) -> Decimal:
    """Quarterly compounded Fixed Deposit maturity formula."""
    r = annual_rate / Decimal("100")
    years = Decimal(tenure_months) / Decimal("12")
    n = Decimal("4")
    factor = (Decimal("1") + (r / n)) ** (n * years)
    return to_decimal(principal * factor)


def compute_rd_maturity(
    monthly_installment: Decimal, annual_rate: Decimal, tenure_months: int
) -> Decimal:
    """Simple quarterly-equivalent RD maturity approximation."""
    r = annual_rate / Decimal("100") / Decimal("12")
    total_principal = monthly_installment * tenure_months
    interest = (
        monthly_installment
        * Decimal(tenure_months * (tenure_months + 1))
        / Decimal("2")
        * r
    )
    return to_decimal(total_principal + interest)


class BankingService:
    """Transactional core banking operations with double-entry ledger integration."""

    @staticmethod
    @transaction.atomic
    def open_account(
        *,
        customer: Customer,
        account_type: str = AccountType.SAVINGS,
        initial_deposit: Decimal | str = ZERO,
        nickname: str = "",
        branch=None,
        actor=None,
    ) -> BankAccount:
        if account_type not in {AccountType.SAVINGS, AccountType.CURRENT}:
            raise ValidationDomainError(
                "Use dedicated FD or RD endpoints to open deposit accounts."
            )
        policy = ACCOUNT_DEFAULTS[account_type]
        deposit = to_decimal(initial_deposit)
        if deposit < ZERO:
            raise ValidationDomainError("Initial deposit cannot be negative.")

        account = BankAccount.objects.create(
            customer=customer,
            branch=branch or customer.branch,
            account_number=generate_account_number(account_type),
            account_type=account_type,
            nickname=nickname or f"FinTechX {account_type.title()}",
            balance=ZERO,
            overdraft_limit=policy["overdraft_limit"],
            interest_rate=policy["interest_rate"],
            daily_transfer_limit=policy["daily_transfer_limit"],
        )
        if deposit > ZERO:
            BankingService.deposit(
                account=account,
                amount=deposit,
                description="Opening deposit",
                actor=actor or customer.user,
            )
            account.refresh_from_db()
        return account

    @staticmethod
    @transaction.atomic
    def deposit(
        *,
        account: BankAccount,
        amount: Decimal | str | float | int,
        description: str = "Cash Deposit Simulation",
        actor=None,
        idempotency_key: str | None = None,
    ):
        from apps.transfers.models import Transaction, TransactionStatus, TransactionType

        amt = ensure_positive_amount(amount, "Deposit amount")
        locked = BankAccount.objects.select_for_update().get(pk=account.pk)
        if locked.status != AccountStatus.ACTIVE:
            raise AccountFrozenError()

        if idempotency_key:
            existing = Transaction.objects.filter(idempotency_key=idempotency_key).first()
            if existing:
                return existing

        locked.balance = to_decimal(locked.balance + amt)
        locked.save(update_fields=["balance", "updated_at"])

        ref = generate_reference("DEP", 10)
        tx = Transaction.objects.create(
            reference=ref,
            account=locked,
            transaction_type=TransactionType.DEPOSIT,
            amount=amt,
            balance_after=locked.balance,
            status=TransactionStatus.COMPLETED,
            description=description[:255],
            idempotency_key=idempotency_key,
        )

        LedgerService.post_journal(
            event_type="CUSTOMER_DEPOSIT",
            description=f"Deposit to {locked.account_number}",
            related_reference=ref,
            created_by=actor,
            legs=[
                JournalLeg("1000-CASH-VAULT", EntrySide.DEBIT, amt, f"Cash in {ref}"),
                JournalLeg("2000-CUSTOMER-DEPOSITS", EntrySide.CREDIT, amt, f"Deposit {locked.account_number}"),
            ],
        )

        NotificationService.notify(
            user=locked.customer.user,
            title="Deposit Credited",
            message=f"${amt} credited to account {locked.account_number}. New balance: ${locked.balance}.",
            category=NotificationCategory.TRANSACTION,
            metadata={"transaction_reference": ref},
        )
        return tx

    @staticmethod
    @transaction.atomic
    def withdraw(
        *,
        account: BankAccount,
        amount: Decimal | str | float | int,
        description: str = "Cash Withdrawal Simulation",
        actor=None,
        idempotency_key: str | None = None,
    ):
        from apps.transfers.models import Transaction, TransactionStatus, TransactionType

        amt = ensure_positive_amount(amount, "Withdrawal amount")
        locked = BankAccount.objects.select_for_update().get(pk=account.pk)
        if locked.status != AccountStatus.ACTIVE:
            raise AccountFrozenError()
        if locked.account_type in {AccountType.FIXED_DEPOSIT, AccountType.RECURRING_DEPOSIT}:
            raise ValidationDomainError("Direct withdrawals are not permitted on term deposit accounts.")

        if idempotency_key:
            existing = Transaction.objects.filter(idempotency_key=idempotency_key).first()
            if existing:
                return existing

        if locked.available_balance < amt:
            raise InsufficientFundsError()

        locked.balance = to_decimal(locked.balance - amt)
        locked.save(update_fields=["balance", "updated_at"])

        ref = generate_reference("WDR", 10)
        tx = Transaction.objects.create(
            reference=ref,
            account=locked,
            transaction_type=TransactionType.WITHDRAWAL,
            amount=amt,
            balance_after=locked.balance,
            status=TransactionStatus.COMPLETED,
            description=description[:255],
            idempotency_key=idempotency_key,
        )

        LedgerService.post_journal(
            event_type="CUSTOMER_WITHDRAWAL",
            description=f"Withdrawal from {locked.account_number}",
            related_reference=ref,
            created_by=actor,
            legs=[
                JournalLeg("2000-CUSTOMER-DEPOSITS", EntrySide.DEBIT, amt, f"Withdraw {locked.account_number}"),
                JournalLeg("1000-CASH-VAULT", EntrySide.CREDIT, amt, f"Cash out {ref}"),
            ],
        )

        NotificationService.notify(
            user=locked.customer.user,
            title="Withdrawal Processed",
            message=f"${amt} withdrawn from account {locked.account_number}. New balance: ${locked.balance}.",
            category=NotificationCategory.TRANSACTION,
            metadata={"transaction_reference": ref},
        )
        return tx

    @staticmethod
    @transaction.atomic
    def open_fixed_deposit(
        *,
        customer: Customer,
        source_account: BankAccount,
        principal_amount: Decimal | str,
        tenure_months: int,
        auto_renew: bool = False,
        actor=None,
    ) -> BankAccount:
        from apps.transfers.models import Transaction, TransactionStatus, TransactionType

        principal = ensure_positive_amount(principal_amount, "Principal amount")
        if tenure_months < 3 or tenure_months > 120:
            raise ValidationDomainError("FD tenure must be between 3 and 120 months.")

        src = BankAccount.objects.select_for_update().get(pk=source_account.pk)
        if src.customer_id != customer.id:
            raise ValidationDomainError("Source account does not belong to customer.")
        if src.status != AccountStatus.ACTIVE:
            raise AccountFrozenError()
        if src.available_balance < principal:
            raise InsufficientFundsError()

        rate = ACCOUNT_DEFAULTS[AccountType.FIXED_DEPOSIT]["interest_rate"]
        if tenure_months >= 24:
            rate += Decimal("0.50")
        maturity_amount = compute_fd_maturity(principal, rate, tenure_months)
        maturity_date = timezone.now().date() + timedelta(days=30 * tenure_months)

        src.balance = to_decimal(src.balance - principal)
        src.save(update_fields=["balance", "updated_at"])

        fd_account = BankAccount.objects.create(
            customer=customer,
            branch=src.branch or customer.branch,
            account_number=generate_account_number(AccountType.FIXED_DEPOSIT),
            account_type=AccountType.FIXED_DEPOSIT,
            nickname=f"FD {tenure_months}M @ {rate}%",
            balance=principal,
            interest_rate=rate,
            daily_transfer_limit=ZERO,
        )
        FixedDepositDetail.objects.create(
            account=fd_account,
            source_account=src,
            principal_amount=principal,
            tenure_months=tenure_months,
            annual_interest_rate=rate,
            maturity_date=maturity_date,
            maturity_amount=maturity_amount,
            auto_renew=auto_renew,
        )

        ref = generate_reference("FDO", 10)
        Transaction.objects.create(
            reference=f"{ref}-OUT",
            account=src,
            counterparty_account=fd_account,
            transaction_type=TransactionType.TRANSFER_OUT,
            amount=principal,
            balance_after=src.balance,
            status=TransactionStatus.COMPLETED,
            description=f"Fixed Deposit booking {fd_account.account_number}",
        )
        Transaction.objects.create(
            reference=f"{ref}-IN",
            account=fd_account,
            counterparty_account=src,
            transaction_type=TransactionType.TRANSFER_IN,
            amount=principal,
            balance_after=fd_account.balance,
            status=TransactionStatus.COMPLETED,
            description=f"Fixed Deposit funded from {src.account_number}",
        )
        return fd_account

    @staticmethod
    @transaction.atomic
    def open_recurring_deposit(
        *,
        customer: Customer,
        source_account: BankAccount,
        monthly_installment: Decimal | str,
        tenure_months: int,
    ) -> BankAccount:
        from apps.transfers.models import Transaction, TransactionStatus, TransactionType

        installment = ensure_positive_amount(monthly_installment, "Monthly installment")
        if tenure_months < 6 or tenure_months > 120:
            raise ValidationDomainError("RD tenure must be between 6 and 120 months.")

        src = BankAccount.objects.select_for_update().get(pk=source_account.pk)
        if src.customer_id != customer.id:
            raise ValidationDomainError("Source account does not belong to customer.")
        if src.status != AccountStatus.ACTIVE:
            raise AccountFrozenError()
        if src.available_balance < installment:
            raise InsufficientFundsError()

        rate = ACCOUNT_DEFAULTS[AccountType.RECURRING_DEPOSIT]["interest_rate"]
        maturity_amount = compute_rd_maturity(installment, rate, tenure_months)
        next_due = timezone.now().date() + timedelta(days=30)

        src.balance = to_decimal(src.balance - installment)
        src.save(update_fields=["balance", "updated_at"])

        rd_account = BankAccount.objects.create(
            customer=customer,
            branch=src.branch or customer.branch,
            account_number=generate_account_number(AccountType.RECURRING_DEPOSIT),
            account_type=AccountType.RECURRING_DEPOSIT,
            nickname=f"RD ${installment}/mo ({tenure_months}M)",
            balance=installment,
            interest_rate=rate,
            daily_transfer_limit=ZERO,
        )
        RecurringDepositDetail.objects.create(
            account=rd_account,
            source_account=src,
            monthly_installment=installment,
            tenure_months=tenure_months,
            installments_paid=1,
            annual_interest_rate=rate,
            next_due_date=next_due,
            maturity_amount=maturity_amount,
        )
        ref = generate_reference("RDO", 10)
        Transaction.objects.create(
            reference=f"{ref}-OUT",
            account=src,
            counterparty_account=rd_account,
            transaction_type=TransactionType.TRANSFER_OUT,
            amount=installment,
            balance_after=src.balance,
            status=TransactionStatus.COMPLETED,
            description=f"RD first installment {rd_account.account_number}",
        )
        Transaction.objects.create(
            reference=f"{ref}-IN",
            account=rd_account,
            counterparty_account=src,
            transaction_type=TransactionType.TRANSFER_IN,
            amount=installment,
            balance_after=rd_account.balance,
            status=TransactionStatus.COMPLETED,
            description=f"RD opened from {src.account_number}",
        )
        return rd_account

    @staticmethod
    @transaction.atomic
    def pay_rd_installment(*, rd_account: BankAccount) -> RecurringDepositDetail:
        from apps.transfers.models import Transaction, TransactionStatus, TransactionType

        rd_locked = BankAccount.objects.select_for_update().get(pk=rd_account.pk)
        detail = rd_locked.recurring_deposit_detail
        if detail.installments_paid >= detail.tenure_months:
            raise ValidationDomainError("All recurring deposit installments are already paid.")
        if not detail.source_account:
            raise ValidationDomainError("No linked funding account for recurring deposit.")

        src = BankAccount.objects.select_for_update().get(pk=detail.source_account_id)
        if src.available_balance < detail.monthly_installment:
            raise InsufficientFundsError()

        amt = detail.monthly_installment
        src.balance = to_decimal(src.balance - amt)
        src.save(update_fields=["balance", "updated_at"])

        rd_locked.balance = to_decimal(rd_locked.balance + amt)
        rd_locked.save(update_fields=["balance", "updated_at"])

        detail.installments_paid += 1
        detail.next_due_date = detail.next_due_date + timedelta(days=30)
        detail.save(update_fields=["installments_paid", "next_due_date", "updated_at"])

        ref = generate_reference("RDI", 10)
        Transaction.objects.create(
            reference=f"{ref}-OUT",
            account=src,
            counterparty_account=rd_locked,
            transaction_type=TransactionType.TRANSFER_OUT,
            amount=amt,
            balance_after=src.balance,
            status=TransactionStatus.COMPLETED,
            description=f"RD installment #{detail.installments_paid}",
        )
        Transaction.objects.create(
            reference=f"{ref}-IN",
            account=rd_locked,
            counterparty_account=src,
            transaction_type=TransactionType.TRANSFER_IN,
            amount=amt,
            balance_after=rd_locked.balance,
            status=TransactionStatus.COMPLETED,
            description=f"RD installment #{detail.installments_paid}",
        )
        return detail

    @staticmethod
    @transaction.atomic
    def set_account_status(*, account: BankAccount, status: str, reason: str = "") -> BankAccount:
        if status not in AccountStatus.values:
            raise ValidationDomainError("Invalid account status.")
        account.status = status
        account.frozen_reason = reason
        account.save(update_fields=["status", "frozen_reason", "updated_at"])
        return account

    @staticmethod
    def generate_statement(
        *, account: BankAccount, period_start: date, period_end: date
    ) -> AccountStatement:
        from apps.transfers.models import Transaction, TransactionType

        if period_start > period_end:
            raise ValidationDomainError("Statement period_start cannot be after period_end.")

        txs = Transaction.objects.filter(
            account=account,
            created_at__date__gte=period_start,
            created_at__date__lte=period_end,
        ).order_by("created_at")

        credit_types = {
            TransactionType.DEPOSIT,
            TransactionType.TRANSFER_IN,
            TransactionType.LOAN_DISBURSEMENT,
            TransactionType.REFUND,
            TransactionType.INTEREST,
        }
        total_credits = ZERO
        total_debits = ZERO
        entries = []
        for tx in txs:
            if tx.transaction_type in credit_types:
                total_credits += tx.amount
            else:
                total_debits += tx.amount
            entries.append(
                {
                    "reference": tx.reference,
                    "type": tx.transaction_type,
                    "amount": str(tx.amount),
                    "balance_after": str(tx.balance_after),
                    "description": tx.description,
                    "timestamp": tx.created_at.isoformat(),
                }
            )

        closing_balance = to_decimal(account.balance)
        opening_balance = to_decimal(closing_balance - total_credits + total_debits)

        return AccountStatement.objects.create(
            account=account,
            statement_number=generate_reference("STM", 8),
            period_start=period_start,
            period_end=period_end,
            opening_balance=opening_balance,
            closing_balance=closing_balance,
            total_credits=to_decimal(total_credits),
            total_debits=to_decimal(total_debits),
            transaction_count=len(entries),
            summary_payload={"transactions": entries},
        )

    @staticmethod
    def render_statement_pdf(statement: AccountStatement) -> bytes:
        """Render a clean PDF bank statement using ReportLab."""
        buffer = io.BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=letter)
        pdf.setTitle(f"Statement {statement.statement_number}")
        pdf.setFont("Helvetica-Bold", 16)
        pdf.drawString(50, 750, "FinTechX Enterprise Banking - Account Statement")
        pdf.setFont("Helvetica", 10)
        pdf.drawString(50, 730, f"Statement #: {statement.statement_number}")
        pdf.drawString(50, 715, f"Account #: {statement.account.account_number}")
        pdf.drawString(50, 700, f"Period: {statement.period_start} to {statement.period_end}")
        pdf.drawString(
            50,
            680,
            f"Opening: ${statement.opening_balance} | Credits: ${statement.total_credits} | "
            f"Debits: ${statement.total_debits} | Closing: ${statement.closing_balance}",
        )
        y = 650
        pdf.setFont("Helvetica-Bold", 9)
        pdf.drawString(50, y, "Reference        Type             Amount       Balance After")
        y -= 15
        pdf.setFont("Helvetica", 9)
        for row in statement.summary_payload.get("transactions", [])[:35]:
            pdf.drawString(
                50,
                y,
                f"{row['reference']:<15}  {row['type']:<15}  ${row['amount']:<10}  ${row['balance_after']}",
            )
            y -= 14
            if y < 60:
                pdf.showPage()
                y = 750
        pdf.save()
        return buffer.getvalue()

    @staticmethod
    @transaction.atomic
    def accrue_daily_interest() -> int:
        from apps.transfers.models import Transaction, TransactionStatus, TransactionType

        credited = 0
        for acc in BankAccount.objects.select_for_update().filter(
            status=AccountStatus.ACTIVE,
            balance__gt=ZERO,
            interest_rate__gt=ZERO,
        ):
            daily_rate = (acc.interest_rate / Decimal("100")) / Decimal("365")
            interest = to_decimal(acc.balance * daily_rate)
            if interest <= ZERO:
                continue
            acc.balance = to_decimal(acc.balance + interest)
            acc.save(update_fields=["balance", "updated_at"])
            ref = generate_reference("INT", 10)
            Transaction.objects.create(
                reference=ref,
                account=acc,
                transaction_type=TransactionType.INTEREST,
                amount=interest,
                balance_after=acc.balance,
                status=TransactionStatus.COMPLETED,
                description="Daily simulated interest accrual",
            )
            LedgerService.post_journal(
                event_type="INTEREST_ACCRUAL",
                description=f"Daily interest for {acc.account_number}",
                related_reference=ref,
                legs=[
                    JournalLeg("5000-INTEREST-EXPENSE", EntrySide.DEBIT, interest, ref),
                    JournalLeg("2000-CUSTOMER-DEPOSITS", EntrySide.CREDIT, interest, ref),
                ],
            )
            credited += 1
        return credited
