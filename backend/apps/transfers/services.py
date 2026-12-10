"""Atomic money transfer engine, duplicate/idempotency checks, and scheduled transfers."""
import hashlib
import json
from datetime import timedelta
from decimal import Decimal

from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from apps.banking.models import AccountStatus, AccountType, BankAccount
from apps.common.exceptions import (
    AccountFrozenError,
    DuplicateIdempotencyError,
    FraudBlockedError,
    InsufficientFundsError,
    ValidationDomainError,
)
from apps.common.money import ZERO, ensure_positive_amount, to_decimal
from apps.common.utils import generate_reference
from apps.ledger.models import EntrySide
from apps.ledger.services import JournalLeg, LedgerService
from apps.operations.models import NotificationCategory
from apps.operations.services import NotificationService

from .models import (
    Beneficiary,
    IdempotencyRecord,
    ScheduledTransfer,
    ScheduledTransferStatus,
    Transaction,
    TransactionStatus,
    TransactionType,
    TransferFrequency,
)


def compute_request_hash(payload: dict) -> str:
    canonical = json.dumps(payload, sort_keys=True, default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class TransferService:
    """Executes atomic, idempotent, fraud-screened internal and external simulated transfers."""

    @staticmethod
    @transaction.atomic
    def execute_transfer(
        *,
        source_account: BankAccount,
        destination_account_number: str,
        amount: Decimal | str | float | int,
        description: str = "Fund Transfer",
        actor=None,
        idempotency_key: str | None = None,
        channel: str = "WEB",
    ) -> dict:
        amt = ensure_positive_amount(amount, "Transfer amount")
        req_hash = compute_request_hash(
            {
                "source": str(source_account.id),
                "dest": destination_account_number,
                "amount": str(amt),
            }
        )

        if idempotency_key:
            existing_idem = IdempotencyRecord.objects.filter(key=idempotency_key).first()
            if existing_idem:
                if existing_idem.request_hash != req_hash:
                    raise DuplicateIdempotencyError(
                        "Idempotency key was already used with different transfer parameters."
                    )
                return existing_idem.response_body

        if source_account.account_number == destination_account_number:
            raise ValidationDomainError("Source and destination accounts cannot be identical.")

        dest_account = BankAccount.objects.filter(account_number=destination_account_number).first()
        if not dest_account:
            raise ValidationDomainError("Destination account number was not found in FinTechX.")

        # Lock accounts in deterministic primary-key order to avoid DB deadlocks
        ordered_ids = sorted([source_account.id, dest_account.id], key=str)
        locked_map = {
            acc.id: acc
            for acc in BankAccount.objects.select_for_update().filter(id__in=ordered_ids)
        }
        src = locked_map[source_account.id]
        dst = locked_map[dest_account.id]

        if src.status != AccountStatus.ACTIVE or dst.status != AccountStatus.ACTIVE:
            raise AccountFrozenError("Both source and destination accounts must be active.")
        if src.account_type in {AccountType.FIXED_DEPOSIT, AccountType.RECURRING_DEPOSIT}:
            raise ValidationDomainError("Transfers out of FD/RD accounts are not allowed.")

        # Enforce daily transfer limit
        today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_outgoing = (
            Transaction.objects.filter(
                account=src,
                transaction_type=TransactionType.TRANSFER_OUT,
                status=TransactionStatus.COMPLETED,
                created_at__gte=today_start,
            ).aggregate(total=Sum("amount"))["total"]
            or ZERO
        )
        if today_outgoing + amt > src.daily_transfer_limit:
            raise ValidationDomainError(
                f"Daily transfer limit of ${src.daily_transfer_limit} exceeded."
            )

        if src.available_balance < amt:
            raise InsufficientFundsError()

        # Real-time ML + Rule Fraud Screening
        from apps.risk_fraud.services import RiskFraudService

        fraud_eval = RiskFraudService.evaluate_transfer(
            source_account=src,
            destination_account=dst,
            amount=amt,
            channel=channel,
        )
        if fraud_eval["action"] == "BLOCK":
            raise FraudBlockedError(
                f"Transfer blocked by fraud engine (risk score {fraud_eval['risk_score']:.2f})."
            )

        # Apply atomic balance changes
        src.balance = to_decimal(src.balance - amt)
        dst.balance = to_decimal(dst.balance + amt)
        src.save(update_fields=["balance", "updated_at"])
        dst.save(update_fields=["balance", "updated_at"])

        base_ref = generate_reference("TRF", 10)
        tx_out = Transaction.objects.create(
            reference=f"{base_ref}-OUT",
            account=src,
            counterparty_account=dst,
            transaction_type=TransactionType.TRANSFER_OUT,
            amount=amt,
            balance_after=src.balance,
            status=TransactionStatus.COMPLETED,
            description=description[:255],
            idempotency_key=idempotency_key,
            risk_score=Decimal(str(round(fraud_eval["risk_score"], 4))),
            is_flagged=fraud_eval["is_flagged"],
            metadata={"channel": channel, "flags": fraud_eval["reasons"]},
        )
        tx_in = Transaction.objects.create(
            reference=f"{base_ref}-IN",
            account=dst,
            counterparty_account=src,
            transaction_type=TransactionType.TRANSFER_IN,
            amount=amt,
            balance_after=dst.balance,
            status=TransactionStatus.COMPLETED,
            description=description[:255],
            risk_score=Decimal(str(round(fraud_eval["risk_score"], 4))),
            is_flagged=fraud_eval["is_flagged"],
            metadata={"channel": channel},
        )

        LedgerService.post_journal(
            event_type="INTERNAL_TRANSFER",
            description=f"Transfer {src.account_number} -> {dst.account_number}",
            related_reference=base_ref,
            created_by=actor,
            legs=[
                JournalLeg("2000-CUSTOMER-DEPOSITS", EntrySide.DEBIT, amt, f"Out {tx_out.reference}"),
                JournalLeg("2000-CUSTOMER-DEPOSITS", EntrySide.CREDIT, amt, f"In {tx_in.reference}"),
            ],
        )

        NotificationService.notify(
            user=src.customer.user,
            title="Transfer Sent",
            message=f"Sent ${amt} to {dst.account_number}. Ref: {base_ref}.",
            category=NotificationCategory.TRANSACTION,
        )
        NotificationService.notify(
            user=dst.customer.user,
            title="Transfer Received",
            message=f"Received ${amt} from {src.account_number}. Ref: {base_ref}.",
            category=NotificationCategory.TRANSACTION,
        )

        result = {
            "transfer_reference": base_ref,
            "debit_reference": tx_out.reference,
            "credit_reference": tx_in.reference,
            "amount": str(amt),
            "source_balance_after": str(src.balance),
            "destination_account_number": dst.account_number,
            "risk_score": round(fraud_eval["risk_score"], 4),
            "is_flagged": fraud_eval["is_flagged"],
            "status": TransactionStatus.COMPLETED,
        }
        if idempotency_key and actor:
            IdempotencyRecord.objects.create(
                key=idempotency_key,
                user=actor,
                endpoint="/api/v1/transfers/execute/",
                request_hash=req_hash,
                response_status=201,
                response_body=result,
            )
        return result


class ScheduledTransferService:
    """Executes due scheduled and recurring transfers."""

    @staticmethod
    def run_due_transfers() -> int:
        now = timezone.now()
        due = ScheduledTransfer.objects.filter(
            status=ScheduledTransferStatus.ACTIVE,
            next_run_at__lte=now,
        ).select_related("source_account", "source_account__customer__user")
        processed = 0
        for item in due:
            try:
                TransferService.execute_transfer(
                    source_account=item.source_account,
                    destination_account_number=item.destination_account_number,
                    amount=item.amount,
                    description=f"Scheduled: {item.description}",
                    actor=item.source_account.customer.user,
                    channel="SCHEDULED",
                )
                item.executions_count += 1
                item.last_error = ""
                if item.frequency == TransferFrequency.ONCE:
                    item.status = ScheduledTransferStatus.COMPLETED
                elif item.frequency == TransferFrequency.WEEKLY:
                    item.next_run_at = item.next_run_at + timedelta(days=7)
                elif item.frequency == TransferFrequency.MONTHLY:
                    item.next_run_at = item.next_run_at + timedelta(days=30)
                item.save(
                    update_fields=["executions_count", "last_error", "status", "next_run_at", "updated_at"]
                )
                processed += 1
            except Exception as exc:
                item.last_error = str(exc)
                item.status = ScheduledTransferStatus.FAILED
                item.save(update_fields=["last_error", "status", "updated_at"])
        return processed


class BeneficiaryService:
    @staticmethod
    def add_beneficiary(*, customer, nickname: str, account_number: str, bank_name: str, ifsc: str):
        is_internal = BankAccount.objects.filter(account_number=account_number).exists()
        return Beneficiary.objects.create(
            customer=customer,
            nickname=nickname,
            account_number=account_number,
            bank_name=bank_name or "FinTechX Core Bank",
            ifsc_or_routing=ifsc or "FXUS0001",
            is_internal=is_internal,
            is_verified=is_internal,
        )
