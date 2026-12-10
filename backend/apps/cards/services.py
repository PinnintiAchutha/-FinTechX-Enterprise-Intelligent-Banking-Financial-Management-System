"""Card issuance, controls, simulated charges, and credit card repayments."""
from decimal import Decimal
import secrets

from django.contrib.auth.hashers import check_password, make_password
from django.db import transaction
from django.utils import timezone

from apps.banking.models import AccountStatus, BankAccount
from apps.common.exceptions import InsufficientFundsError, ValidationDomainError
from apps.common.money import ZERO, ensure_positive_amount, to_decimal
from apps.common.utils import generate_reference
from apps.customers.models import Customer
from apps.ledger.models import EntrySide
from apps.ledger.services import JournalLeg, LedgerService

from .models import Card, CardNetwork, CardStatus, CardType


class CardService:
    """Manages simulated debit & credit card lifecycle and transactions."""

    @staticmethod
    @transaction.atomic
    def issue_card(
        *,
        customer: Customer,
        account: BankAccount,
        card_type: str = CardType.DEBIT,
        network: str = CardNetwork.VISA,
        pin: str = "1234",
        daily_limit: Decimal | str = Decimal("5000.00"),
        credit_limit: Decimal | str = Decimal("10000.00"),
    ) -> Card:
        if account.customer_id != customer.id:
            raise ValidationDomainError("Card account must belong to the customer.")
        if len(pin) != 4 or not pin.isdigit():
            raise ValidationDomainError("Card PIN must be a 4-digit numeric code.")

        prefix = "4" if network == CardNetwork.VISA else "5"
        last4 = "".join(str(secrets.randbelow(10)) for _ in range(4))
        masked = f"{prefix}*** **** **** {last4}"
        now = timezone.now()

        return Card.objects.create(
            customer=customer,
            account=account,
            card_token=generate_reference("CRD", 12),
            card_last4=last4,
            card_number_masked=masked,
            card_type=card_type,
            network=network,
            cardholder_name=customer.user.full_name.upper() or customer.user.username.upper(),
            expiry_month=now.month,
            expiry_year=now.year + 4,
            daily_limit=to_decimal(daily_limit),
            credit_limit=to_decimal(credit_limit) if card_type == CardType.CREDIT else ZERO,
            pin_hash=make_password(pin),
        )

    @staticmethod
    def set_status(*, card: Card, status: str) -> Card:
        if card.status == CardStatus.BLOCKED and status != CardStatus.BLOCKED:
            raise ValidationDomainError("Permanently blocked cards cannot be reactivated.")
        card.status = status
        card.save(update_fields=["status", "updated_at"])
        return card

    @staticmethod
    def change_pin(*, card: Card, current_pin: str, new_pin: str) -> Card:
        if not check_password(current_pin, card.pin_hash):
            raise ValidationDomainError("Current PIN is incorrect.")
        if len(new_pin) != 4 or not new_pin.isdigit():
            raise ValidationDomainError("New PIN must be 4 digits.")
        card.pin_hash = make_password(new_pin)
        card.save(update_fields=["pin_hash", "updated_at"])
        return card

    @staticmethod
    @transaction.atomic
    def charge_card(
        *,
        card: Card,
        amount: Decimal | str,
        merchant_name: str,
        category: str = "SHOPPING",
        is_online: bool = True,
        is_international: bool = False,
        actor=None,
    ):
        from apps.finance.services import ExpenseService
        from apps.transfers.models import Transaction, TransactionStatus, TransactionType

        amt = ensure_positive_amount(amount, "Card charge amount")
        locked_card = Card.objects.select_for_update().get(pk=card.pk)
        if locked_card.status != CardStatus.ACTIVE:
            raise ValidationDomainError(f"Card is {locked_card.status} and cannot be charged.")
        if is_online and not locked_card.online_payments_enabled:
            raise ValidationDomainError("Online payments are disabled for this card.")
        if is_international and not locked_card.international_enabled:
            raise ValidationDomainError("International transactions are disabled for this card.")
        if amt > locked_card.daily_limit:
            raise ValidationDomainError(f"Charge exceeds card daily limit of ${locked_card.daily_limit}.")

        ref = generate_reference("CHG", 10)
        acc = BankAccount.objects.select_for_update().get(pk=locked_card.account_id)
        if acc.status != AccountStatus.ACTIVE:
            raise ValidationDomainError("Linked bank account is not active.")

        if locked_card.card_type == CardType.DEBIT:
            if acc.available_balance < amt:
                raise InsufficientFundsError()
            acc.balance = to_decimal(acc.balance - amt)
            acc.save(update_fields=["balance", "updated_at"])
            tx = Transaction.objects.create(
                reference=ref,
                account=acc,
                transaction_type=TransactionType.CARD_CHARGE,
                amount=amt,
                balance_after=acc.balance,
                status=TransactionStatus.COMPLETED,
                description=f"Debit card purchase at {merchant_name}",
                metadata={"card_last4": locked_card.card_last4, "category": category},
            )
            LedgerService.post_journal(
                event_type="DEBIT_CARD_PURCHASE",
                description=f"Debit card {locked_card.card_last4} at {merchant_name}",
                related_reference=ref,
                created_by=actor,
                legs=[
                    JournalLeg("2000-CUSTOMER-DEPOSITS", EntrySide.DEBIT, amt, ref),
                    JournalLeg("2100-PAYMENT-CLEARING", EntrySide.CREDIT, amt, merchant_name),
                ],
            )
        else:
            available_credit = to_decimal(
                locked_card.credit_limit - locked_card.outstanding_credit_balance
            )
            if available_credit < amt:
                raise InsufficientFundsError("Insufficient credit limit on card.")
            locked_card.outstanding_credit_balance = to_decimal(
                locked_card.outstanding_credit_balance + amt
            )
            locked_card.save(update_fields=["outstanding_credit_balance", "updated_at"])
            tx = Transaction.objects.create(
                reference=ref,
                account=acc,
                transaction_type=TransactionType.CARD_CHARGE,
                amount=amt,
                balance_after=acc.balance,
                status=TransactionStatus.COMPLETED,
                description=f"Credit card purchase at {merchant_name}",
                metadata={"card_last4": locked_card.card_last4, "category": category},
            )
            LedgerService.post_journal(
                event_type="CREDIT_CARD_PURCHASE",
                description=f"Credit card {locked_card.card_last4} at {merchant_name}",
                related_reference=ref,
                created_by=actor,
                legs=[
                    JournalLeg("1200-LOAN-RECEIVABLE", EntrySide.DEBIT, amt, ref),
                    JournalLeg("2100-PAYMENT-CLEARING", EntrySide.CREDIT, amt, merchant_name),
                ],
            )

        ExpenseService.record_expense(
            customer=locked_card.customer,
            account=acc,
            category=category,
            merchant=merchant_name,
            amount=amt,
            description=f"Card ****{locked_card.card_last4}",
            transaction_reference=ref,
        )
        return tx

    @staticmethod
    @transaction.atomic
    def repay_credit_card(*, card: Card, amount: Decimal | str, actor=None) -> Card:
        from apps.transfers.models import Transaction, TransactionStatus, TransactionType

        if card.card_type != CardType.CREDIT:
            raise ValidationDomainError("Repayment applies only to credit cards.")
        amt = ensure_positive_amount(amount, "Repayment amount")
        locked = Card.objects.select_for_update().get(pk=card.pk)
        pay_amt = min(amt, locked.outstanding_credit_balance)
        if pay_amt <= ZERO:
            raise ValidationDomainError("No outstanding credit balance to repay.")

        acc = BankAccount.objects.select_for_update().get(pk=locked.account_id)
        if acc.available_balance < pay_amt:
            raise InsufficientFundsError()
        acc.balance = to_decimal(acc.balance - pay_amt)
        acc.save(update_fields=["balance", "updated_at"])

        locked.outstanding_credit_balance = to_decimal(locked.outstanding_credit_balance - pay_amt)
        locked.save(update_fields=["outstanding_credit_balance", "updated_at"])

        ref = generate_reference("CCR", 10)
        Transaction.objects.create(
            reference=ref,
            account=acc,
            transaction_type=TransactionType.TRANSFER_OUT,
            amount=pay_amt,
            balance_after=acc.balance,
            status=TransactionStatus.COMPLETED,
            description=f"Credit card repayment ****{locked.card_last4}",
        )
        LedgerService.post_journal(
            event_type="CREDIT_CARD_REPAYMENT",
            description=f"Credit card repayment ****{locked.card_last4}",
            related_reference=ref,
            created_by=actor,
            legs=[
                JournalLeg("2000-CUSTOMER-DEPOSITS", EntrySide.DEBIT, pay_amt, ref),
                JournalLeg("1200-LOAN-RECEIVABLE", EntrySide.CREDIT, pay_amt, ref),
            ],
        )
        return locked
