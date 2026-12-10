"""Recurring merchant and subscription spend detection."""
from django.db.models import Avg, Count, Sum

from apps.customers.models import Customer
from apps.finance.models import Expense


def detect_recurring_merchants(*, customer: Customer, min_occurrences: int = 2) -> list[dict]:
    """Identify merchants billed repeatedly to highlight subscriptions."""
    rows = (
        Expense.objects.filter(customer=customer)
        .values("merchant", "category")
        .annotate(charges=Count("id"), total_spent=Sum("amount"), avg_charge=Avg("amount"))
        .filter(charges__gte=min_occurrences)
        .order_by("-total_spent")
    )
    return [
        {
            "merchant": r["merchant"],
            "category": r["category"],
            "occurrences": r["charges"],
            "total_spent": str(r["total_spent"]),
            "avg_charge": f"{float(r['avg_charge']):.2f}",
        }
        for r in rows
    ]
