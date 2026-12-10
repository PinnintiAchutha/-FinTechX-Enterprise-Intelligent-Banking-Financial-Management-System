"""Bank-wide deposit mix analytics across Savings, Current, FD, and RD accounts."""
from django.db.models import Count, Sum

from apps.banking.models import BankAccount


def compute_deposit_mix_by_account_type() -> list[dict]:
    """Aggregate account counts and total balances by BankAccount.account_type."""
    rows = (
        BankAccount.objects.values("account_type")
        .annotate(accounts_count=Count("id"), total_balance=Sum("balance"))
        .order_by("account_type")
    )
    return [
        {
            "account_type": r["account_type"],
            "accounts_count": r["accounts_count"],
            "total_balance": float(r["total_balance"] or 0),
        }
        for r in rows
    ]
