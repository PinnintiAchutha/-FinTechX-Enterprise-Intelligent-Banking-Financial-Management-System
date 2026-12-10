"""Payment Gateway simulation and Refund processing services."""
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.banking.models import AccountStatus, BankAccount
from apps.common.exceptions import (
    AccountFrozenError,
    InsufficientFundsError,
    ValidationDomainError,
)
from apps.common.money import ensure_positive_amount, to_decimal
from apps.common.utils import generate_reference
from apps.ledger.models import EntrySide
from apps.ledger.services import JournalLeg, LedgerService
from apps.operations.models import NotificationCategory
from apps.operations.services import NotificationService

from .models import PaymentGatewayTransaction, PaymentStatus, Refund, RefundStatus


class PaymentService:
    """Handles simulated gateway checkouts and full/partial refunds."""

    @staticmethod
    @transaction.atomic
    def process_gateway_payment(
        *,
        customer,
        account: BankAccount,
        merchant_name: str,
        merchant_category: str,
        amount: Decimal | str,
        gateway_provider: str = "FinTechXPay",
        idempotency_key: str | None = None,
        actor=None,
    ) -> PaymentGatewayTransaction:
        from apps.finance.services import ExpenseService
        from apps.transfers.models import Transaction, TransactionStatus, TransactionType

        if idempotency_key:
            existing = PaymentGatewayTransaction.objects.filter(
                idempotency_key=idempotency_key
            ).first()
            if existing:
                return existing

        amt = ensure_positive_amount(amount, "Payment amount")
        locked = BankAccount.objects.select_for_update().get(pk=account.pk)
        if locked.customer_id != customer.id:
            raise ValidationDomainError("Account does not belong to customer.")
        if locked.status != AccountStatus.ACTIVE:
            raise AccountFrozenError()
        if locked.available_balance < amt:
            raise InsufficientFundsError()

        locked.balance = to_decimal(locked.balance - amt)
        locked.save(update_fields=["balance", "updated_at"])

        pay_ref = generate_reference("PAY", 10)
        tx_ref = generate_reference("PGW", 10)

        Transaction.objects.create(
            reference=tx_ref,
            account=locked,
            transaction_type=TransactionType.PAYMENT_GATEWAY,
            amount=amt,
            balance_after=locked.balance,
            status=TransactionStatus.COMPLETED,
            description=f"Payment to {merchant_name} ({gateway_provider})",
            metadata={"payment_reference": pay_ref, "category": merchant_category},
        )

        LedgerService.post_journal(
            event_type="PAYMENT_GATEWAY_CAPTURE",
            description=f"Payment {pay_ref} to {merchant_name}",
            related_reference=pay_ref,
            created_by=actor,
            legs=[
                JournalLeg("2000-CUSTOMER-DEPOSITS", EntrySide.DEBIT, amt, pay_ref),
                JournalLeg("2100-PAYMENT-CLEARING", EntrySide.CREDIT, amt, merchant_name),
            ],
        )

        payment = PaymentGatewayTransaction.objects.create(
            payment_reference=pay_ref,
            customer=customer,
            account=locked,
            merchant_name=merchant_name,
            merchant_category=merchant_category,
            amount=amt,
            gateway_provider=gateway_provider,
            status=PaymentStatus.CAPTURED,
            idempotency_key=idempotency_key,
            callback_payload={
                "simulated_gateway": gateway_provider,
                "auth_code": generate_reference("AUTH", 6),
                "transaction_reference": tx_ref,
            },
        )

        ExpenseService.record_expense(
            customer=customer,
            account=locked,
            category=merchant_category,
            merchant=merchant_name,
            amount=amt,
            description=f"Gateway payment {pay_ref}",
            transaction_reference=tx_ref,
        )

        NotificationService.notify(
            user=customer.user,
            title="Payment Authorized",
            message=f"Paid ${amt} to {merchant_name}. Ref: {pay_ref}.",
            category=NotificationCategory.TRANSACTION,
        )
        return payment

    @staticmethod
    @transaction.atomic
    def process_refund(
        *,
        payment: PaymentGatewayTransaction,
        amount: Decimal | str,
        reason: str,
        processed_by=None,
    ) -> Refund:
        from apps.transfers.models import Transaction, TransactionStatus, TransactionType

        amt = ensure_positive_amount(amount, "Refund amount")
        locked_payment = PaymentGatewayTransaction.objects.select_for_update().get(pk=payment.pk)
        refundable = to_decimal(locked_payment.amount - locked_payment.refunded_amount)
        if amt > refundable:
            raise ValidationDomainError(f"Maximum refundable amount is ${refundable}.")

        acc = BankAccount.objects.select_for_update().get(pk=locked_payment.account_id)
        acc.balance = to_decimal(acc.balance + amt)
        acc.save(update_fields=["balance", "updated_at"])

        refund_ref = generate_reference("RFD", 10)
        Transaction.objects.create(
            reference=refund_ref,
            account=acc,
            transaction_type=TransactionType.REFUND,
            amount=amt,
            balance_after=acc.balance,
            status=TransactionStatus.COMPLETED,
            description=f"Refund for {locked_payment.payment_reference}: {reason}",
        )

        LedgerService.post_journal(
            event_type="PAYMENT_REFUND",
            description=f"Refund {refund_ref} for {locked_payment.payment_reference}",
            related_reference=refund_ref,
            created_by=processed_by,
            legs=[
                JournalLeg("2100-PAYMENT-CLEARING", EntrySide.DEBIT, amt, refund_ref),
                JournalLeg("2000-CUSTOMER-DEPOSITS", EntrySide.CREDIT, amt, acc.account_number),
            ],
        )

        locked_payment.refunded_amount = to_decimal(locked_payment.refunded_amount + amt)
        locked_payment.status = (
            PaymentStatus.REFUNDED
            if locked_payment.refunded_amount == locked_payment.amount
            else PaymentStatus.PARTIALLY_REFUNDED
        )
        locked_payment.save(update_fields=["refunded_amount", "status", "updated_at"])

        refund = Refund.objects.create(
            refund_reference=refund_ref,
            payment=locked_payment,
            amount=amt,
            reason=reason,
            status=RefundStatus.PROCESSED,
            processed_by=processed_by,
            processed_at=timezone.now(),
        )
        NotificationService.notify(
            user=locked_payment.customer.user,
            title="Refund Credited",
            message=f"${amt} refunded for {locked_payment.merchant_name}. Ref: {refund_ref}.",
            category=NotificationCategory.TRANSACTION,
        )
        return refund
