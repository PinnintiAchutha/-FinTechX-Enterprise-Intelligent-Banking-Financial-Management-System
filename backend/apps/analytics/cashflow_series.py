"""Customer daily inflow, outflow, and net cashflow time-series builder."""
from datetime import timedelta

from django.db.models import Sum
from django.db.models.functions import TruncDate
from django.utils import timezone

from apps.common.money import ZERO, to_decimal
from apps.customers.models import Customer
from apps.transfers.models import Transaction, TransactionType

INFLOW_TYPES = {
    TransactionType.DEPOSIT,
    TransactionType.TRANSFER_IN,
    TransactionType.LOAN_DISBURSEMENT,
    TransactionType.REFUND,
    TransactionType.INTEREST,
}


def compute_customer_net_cashflow_series(*, customer: Customer, days: int = 30) -> list[dict]:
    """Return daily inflow, outflow, and net cashflow series for customer charts."""
    since = timezone.now() - timedelta(days=days)
    rows = (
        Transaction.objects.filter(account__customer=customer, created_at__gte=since)
        .annotate(day=TruncDate("created_at"))
        .values("day", "transaction_type")
        .annotate(total=Sum("amount"))
        .order_by("day")
    )
    by_day: dict[str, dict] = {}
    for row in rows:
        day_key = str(row["day"])
        bucket = by_day.setdefault(day_key, {"date": day_key, "inflow": ZERO, "outflow": ZERO})
        if row["transaction_type"] in INFLOW_TYPES:
            bucket["inflow"] = to_decimal(bucket["inflow"] + row["total"])
        else:
            bucket["outflow"] = to_decimal(bucket["outflow"] + row["total"])

    return [
        {
            "date": item["date"],
            "inflow": float(item["inflow"]),
            "outflow": float(item["outflow"]),
            "net": float(to_decimal(item["inflow"] - item["outflow"])),
        }
        for item in by_day.values()
    ]
