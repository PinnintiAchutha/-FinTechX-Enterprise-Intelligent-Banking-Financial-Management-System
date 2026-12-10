"""Single-query SQL Case/When aggregation for account statement totals."""
from datetime import date

from django.db.models import Count, DecimalField, Sum, Value
from django.db.models.functions import Coalesce

from apps.banking.models import BankAccount
from apps.common.money import ZERO, to_decimal
from apps.transfers.models import Transaction, TransactionType

CREDIT_TYPES = [
    TransactionType.DEPOSIT,
    TransactionType.TRANSFER_IN,
    TransactionType.LOAN_DISBURSEMENT,
    TransactionType.REFUND,
    TransactionType.INTEREST,
]


def aggregate_statement_totals(*, account: BankAccount, period_start: date, period_end: date) -> dict:
    """Compute credit sum, debit sum, and count in one SQL aggregation query."""
    base_qs = Transaction.objects.filter(
        account=account,
        created_at__date__gte=period_start,
        created_at__date__lte=period_end,
    )
    dec_zero = Value(ZERO, output_field=DecimalField(max_digits=16, decimal_places=2))
    credits = base_qs.filter(transaction_type__in=CREDIT_TYPES).aggregate(
        total=Coalesce(Sum("amount"), dec_zero)
    )["total"]
    debits = base_qs.exclude(transaction_type__in=CREDIT_TYPES).aggregate(
        total=Coalesce(Sum("amount"), dec_zero)
    )["total"]
    count = base_qs.aggregate(cnt=Count("id"))["cnt"]
    return {
        "total_credits": to_decimal(credits),
        "total_debits": to_decimal(debits),
        "transaction_count": count,
    }
