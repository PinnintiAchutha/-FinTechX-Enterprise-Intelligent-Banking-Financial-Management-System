"""EMI calculation, amortization schedules, loan approval, disbursement, and repayment."""
from datetime import timedelta
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.banking.models import AccountStatus, BankAccount
from apps.common.exceptions import InsufficientFundsError, ValidationDomainError
from apps.common.money import ZERO, ensure_positive_amount, to_decimal
from apps.common.utils import generate_reference
from apps.customers.models import Customer
from apps.ledger.models import EntrySide
from apps.ledger.services import JournalLeg, LedgerService
from apps.operations.models import NotificationCategory
from apps.operations.services import NotificationService

from .models import (
    EMISchedule,
    EMIStatus,
    Loan,
    LoanApplication,
    LoanApplicationStatus,
    LoanProduct,
    LoanStatus,
)


def calculate_emi_schedule(
    *, principal: Decimal, annual_rate: Decimal, tenure_months: int
) -> dict:
    """Compute exact reducing-balance monthly EMI and full amortization schedule."""
    p = ensure_positive_amount(principal, "Loan principal")
    if tenure_months < 1 or tenure_months > 360:
        raise ValidationDomainError("Tenure must be between 1 and 360 months.")
    rate = to_decimal(annual_rate)
    if rate < ZERO:
        raise ValidationDomainError("Interest rate cannot be negative.")

    monthly_rate = (rate / Decimal("100")) / Decimal("12")
    if monthly_rate == ZERO:
        emi = to_decimal(p / Decimal(tenure_months))
    else:
        one_plus_r_n = (Decimal("1") + monthly_rate) ** tenure_months
        emi = to_decimal(p * monthly_rate * one_plus_r_n / (one_plus_r_n - Decimal("1")))

    schedule = []
    remaining = p
    total_interest = ZERO
    total_payable = ZERO

    for idx in range(1, tenure_months + 1):
        interest_comp = to_decimal(remaining * monthly_rate)
        if idx == tenure_months:
            principal_comp = remaining
            installment_total = to_decimal(principal_comp + interest_comp)
        else:
            principal_comp = to_decimal(emi - interest_comp)
            installment_total = emi
        remaining = to_decimal(max(ZERO, remaining - principal_comp))
        total_interest += interest_comp
        total_payable += installment_total
        schedule.append(
            {
                "installment_number": idx,
                "principal_component": principal_comp,
                "interest_component": interest_comp,
                "total_emi": installment_total,
                "remaining_balance": remaining,
            }
        )

    return {
        "principal": p,
        "annual_interest_rate": rate,
        "tenure_months": tenure_months,
        "monthly_emi": emi,
        "total_interest": to_decimal(total_interest),
        "total_payable": to_decimal(total_payable),
        "schedule": schedule,
    }


class LoanService:
    """Manages loan catalog, applications, ML eligibility, disbursement, and EMI repayments."""

    @staticmethod
    def ensure_default_products() -> None:
        defaults = [
            (
                "PERSONAL",
                "Personal Flex Loan",
                "1000.00",
                "75000.00",
                6,
                60,
                "11.25",
                "Unsecured personal financing with fixed monthly EMIs.",
            ),
            (
                "HOME",
                "Home Mortgage Loan",
                "25000.00",
                "1000000.00",
                24,
                360,
                "6.95",
                "Long-term residential property financing.",
            ),
            (
                "AUTO",
                "Auto Mobility Loan",
                "5000.00",
                "150000.00",
                12,
                84,
                "8.50",
                "Vehicle purchase loan with rapid digital approval.",
            ),
            (
                "BUSINESS",
                "SME Working Capital",
                "10000.00",
                "500000.00",
                6,
                60,
                "9.75",
                "Enterprise expansion and working capital credit facility.",
            ),
        ]
        for code, name, min_a, max_a, min_t, max_t, rate, desc in defaults:
            LoanProduct.objects.get_or_create(
                code=code,
                defaults={
                    "name": name,
                    "min_amount": min_a,
                    "max_amount": max_a,
                    "min_tenure_months": min_t,
                    "max_tenure_months": max_t,
                    "annual_interest_rate": rate,
                    "description": desc,
                },
            )

    @staticmethod
    @transaction.atomic
    def submit_application(
        *,
        customer: Customer,
        product: LoanProduct,
        disbursement_account: BankAccount,
        requested_amount: Decimal | str,
        tenure_months: int,
        purpose: str,
        annual_income_declared: Decimal | str,
        existing_monthly_debt: Decimal | str = ZERO,
    ) -> LoanApplication:
        amt = ensure_positive_amount(requested_amount, "Requested loan amount")
        if amt < product.min_amount or amt > product.max_amount:
            raise ValidationDomainError(
                f"Loan amount must be between ${product.min_amount} and ${product.max_amount}."
            )
        if tenure_months < product.min_tenure_months or tenure_months > product.max_tenure_months:
            raise ValidationDomainError(
                f"Tenure must be between {product.min_tenure_months} and {product.max_tenure_months} months."
            )
        if disbursement_account.customer_id != customer.id:
            raise ValidationDomainError("Disbursement account must belong to the customer.")

        from apps.ml_engine.services import LoanEligibilityService

        emi_preview = calculate_emi_schedule(
            principal=amt,
            annual_rate=product.annual_interest_rate,
            tenure_months=tenure_months,
        )
        ml_result = LoanEligibilityService.predict_eligibility(
            annual_income=float(annual_income_declared),
            requested_amount=float(amt),
            tenure_months=tenure_months,
            existing_monthly_debt=float(existing_monthly_debt),
            proposed_emi=float(emi_preview["monthly_emi"]),
            kyc_verified=(customer.kyc_status == "VERIFIED"),
        )

        app = LoanApplication.objects.create(
            application_number=generate_reference("LAP", 8),
            customer=customer,
            product=product,
            disbursement_account=disbursement_account,
            requested_amount=amt,
            tenure_months=tenure_months,
            purpose=purpose,
            annual_income_declared=to_decimal(annual_income_declared),
            existing_monthly_debt=to_decimal(existing_monthly_debt),
            ml_eligibility_score=Decimal(str(round(ml_result["approval_probability"], 4))),
            ml_recommended_decision=ml_result["recommended_decision"],
        )
        NotificationService.notify(
            user=customer.user,
            title=f"Loan Application Received ({app.application_number})",
            message=f"Application for ${amt} submitted. ML recommendation: {app.ml_recommended_decision}.",
            category=NotificationCategory.LOAN,
        )
        return app

    @staticmethod
    @transaction.atomic
    def decide_and_disburse(
        *,
        application: LoanApplication,
        reviewer,
        decision: str,
        notes: str = "",
    ) -> LoanApplication:
        from apps.transfers.models import Transaction, TransactionStatus, TransactionType

        if application.status != LoanApplicationStatus.PENDING:
            raise ValidationDomainError("Loan application has already been processed.")
        if decision not in {"APPROVE", "REJECT"}:
            raise ValidationDomainError("Decision must be APPROVE or REJECT.")

        application.reviewed_by = reviewer
        application.review_notes = notes

        if decision == "REJECT":
            application.status = LoanApplicationStatus.REJECTED
            application.save(
                update_fields=["status", "reviewed_by", "review_notes", "updated_at"]
            )
            NotificationService.notify(
                user=application.customer.user,
                title=f"Loan Application Rejected ({application.application_number})",
                message=notes or "Your loan application did not meet underwriting criteria.",
                category=NotificationCategory.LOAN,
            )
            return application

        # Approve & Disburse atomically
        account = BankAccount.objects.select_for_update().get(pk=application.disbursement_account_id)
        if account.status != AccountStatus.ACTIVE:
            raise ValidationDomainError("Disbursement account is not active.")

        calc = calculate_emi_schedule(
            principal=application.requested_amount,
            annual_rate=application.product.annual_interest_rate,
            tenure_months=application.tenure_months,
        )
        now = timezone.now()
        first_due = now.date() + timedelta(days=30)

        loan = Loan.objects.create(
            loan_number=generate_reference("LON", 8),
            application=application,
            customer=application.customer,
            disbursement_account=account,
            principal_amount=application.requested_amount,
            annual_interest_rate=application.product.annual_interest_rate,
            tenure_months=application.tenure_months,
            emi_amount=calc["monthly_emi"],
            outstanding_principal=application.requested_amount,
            total_interest_payable=calc["total_interest"],
            disbursed_at=now,
            next_due_date=first_due,
        )

        schedule_objs = [
            EMISchedule(
                loan=loan,
                installment_number=item["installment_number"],
                due_date=now.date() + timedelta(days=30 * item["installment_number"]),
                principal_component=item["principal_component"],
                interest_component=item["interest_component"],
                total_emi=item["total_emi"],
                remaining_balance=item["remaining_balance"],
            )
            for item in calc["schedule"]
        ]
        EMISchedule.objects.bulk_create(schedule_objs)

        account.balance = to_decimal(account.balance + loan.principal_amount)
        account.save(update_fields=["balance", "updated_at"])

        ref = generate_reference("LDS", 10)
        Transaction.objects.create(
            reference=ref,
            account=account,
            transaction_type=TransactionType.LOAN_DISBURSEMENT,
            amount=loan.principal_amount,
            balance_after=account.balance,
            status=TransactionStatus.COMPLETED,
            description=f"Loan disbursement {loan.loan_number}",
        )

        LedgerService.post_journal(
            event_type="LOAN_DISBURSEMENT",
            description=f"Disbursement for {loan.loan_number}",
            related_reference=ref,
            created_by=reviewer,
            legs=[
                JournalLeg("1200-LOAN-RECEIVABLE", EntrySide.DEBIT, loan.principal_amount, loan.loan_number),
                JournalLeg("2000-CUSTOMER-DEPOSITS", EntrySide.CREDIT, loan.principal_amount, account.account_number),
            ],
        )

        application.status = LoanApplicationStatus.DISBURSED
        application.save(update_fields=["status", "reviewed_by", "review_notes", "updated_at"])

        NotificationService.notify(
            user=application.customer.user,
            title=f"Loan Disbursed ({loan.loan_number})",
            message=f"${loan.principal_amount} credited to {account.account_number}. Monthly EMI: ${loan.emi_amount}.",
            category=NotificationCategory.LOAN,
        )
        return application

    @staticmethod
    @transaction.atomic
    def pay_next_emi(*, loan: Loan, source_account: BankAccount, actor=None) -> EMISchedule:
        from apps.transfers.models import Transaction, TransactionStatus, TransactionType

        locked_loan = Loan.objects.select_for_update().get(pk=loan.pk)
        if locked_loan.status != LoanStatus.ACTIVE:
            raise ValidationDomainError("Loan is not active.")

        installment = (
            EMISchedule.objects.select_for_update()
            .filter(loan=locked_loan, status__in=[EMIStatus.UPCOMING, EMIStatus.OVERDUE])
            .order_by("installment_number")
            .first()
        )
        if not installment:
            raise ValidationDomainError("No unpaid EMI installments remain.")

        acc = BankAccount.objects.select_for_update().get(pk=source_account.pk)
        if acc.status != AccountStatus.ACTIVE:
            raise ValidationDomainError("Payment account is not active.")
        due_total = to_decimal(installment.total_emi + installment.penalty_amount)
        if acc.available_balance < due_total:
            raise InsufficientFundsError()

        acc.balance = to_decimal(acc.balance - due_total)
        acc.save(update_fields=["balance", "updated_at"])

        ref = generate_reference("EMI", 10)
        Transaction.objects.create(
            reference=ref,
            account=acc,
            transaction_type=TransactionType.EMI_PAYMENT,
            amount=due_total,
            balance_after=acc.balance,
            status=TransactionStatus.COMPLETED,
            description=f"EMI #{installment.installment_number} for {locked_loan.loan_number}",
        )

        legs = [JournalLeg("2000-CUSTOMER-DEPOSITS", EntrySide.DEBIT, due_total, ref)]
        if installment.principal_component > ZERO:
            legs.append(
                JournalLeg(
                    "1200-LOAN-RECEIVABLE",
                    EntrySide.CREDIT,
                    installment.principal_component,
                    f"Principal {locked_loan.loan_number}",
                )
            )
        if installment.interest_component > ZERO:
            legs.append(
                JournalLeg(
                    "4000-INTEREST-INCOME",
                    EntrySide.CREDIT,
                    installment.interest_component,
                    f"Interest {locked_loan.loan_number}",
                )
            )
        if installment.penalty_amount > ZERO:
            legs.append(
                JournalLeg(
                    "4100-FEE-INCOME",
                    EntrySide.CREDIT,
                    installment.penalty_amount,
                    f"Penalty {locked_loan.loan_number}",
                )
            )
        LedgerService.post_journal(
            event_type="EMI_REPAYMENT",
            description=f"EMI #{installment.installment_number} for {locked_loan.loan_number}",
            related_reference=ref,
            created_by=actor,
            legs=legs,
        )

        installment.status = EMIStatus.PAID
        installment.paid_at = timezone.now()
        installment.transaction_reference = ref
        installment.save(update_fields=["status", "paid_at", "transaction_reference", "updated_at"])

        locked_loan.outstanding_principal = to_decimal(
            max(ZERO, locked_loan.outstanding_principal - installment.principal_component)
        )
        next_unpaid = (
            EMISchedule.objects.filter(
                loan=locked_loan, status__in=[EMIStatus.UPCOMING, EMIStatus.OVERDUE]
            )
            .order_by("installment_number")
            .first()
        )
        if next_unpaid:
            locked_loan.next_due_date = next_unpaid.due_date
        else:
            locked_loan.status = LoanStatus.PAID_OFF
            locked_loan.next_due_date = None
        locked_loan.save(
            update_fields=["outstanding_principal", "next_due_date", "status", "updated_at"]
        )
        return installment

    @staticmethod
    def process_overdue_emis() -> int:
        today = timezone.now().date()
        overdue = EMISchedule.objects.filter(
            status=EMIStatus.UPCOMING, due_date__lt=today
        )
        count = 0
        for item in overdue:
            item.status = EMIStatus.OVERDUE
            if item.penalty_amount == ZERO:
                item.penalty_amount = to_decimal(item.total_emi * Decimal("0.02"))
            item.save(update_fields=["status", "penalty_amount", "updated_at"])
            count += 1
        return count
