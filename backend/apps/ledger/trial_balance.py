"""Single-query SQL trial balance calculator across all LedgerEntry rows."""
from django.db.models import DecimalField, Sum, Value
from django.db.models.functions import Coalesce

from apps.common.money import ZERO, to_decimal
from apps.ledger.models import EntrySide, LedgerEntry


def compute_trial_balance_sql() -> dict:
    """Calculate total debits, total credits, and balance state directly in SQL."""
    dec_zero = Value(ZERO, output_field=DecimalField(max_digits=18, decimal_places=2))
    total_debits = LedgerEntry.objects.filter(side=EntrySide.DEBIT).aggregate(
        total=Coalesce(Sum("amount"), dec_zero)
    )["total"]
    total_credits = LedgerEntry.objects.filter(side=EntrySide.CREDIT).aggregate(
        total=Coalesce(Sum("amount"), dec_zero)
    )["total"]
    debits = to_decimal(total_debits)
    credits = to_decimal(total_credits)
    return {
        "total_debits": debits,
        "total_credits": credits,
        "variance": abs(debits - credits),
        "is_balanced": debits == credits,
    }
