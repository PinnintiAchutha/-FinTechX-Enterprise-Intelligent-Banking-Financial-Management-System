"""SQL monthly expense rollup using TruncMonth."""
from django.db.models import Sum
from django.db.models.functions import TruncMonth

from apps.customers.models import Customer
from apps.finance.models import Expense


def monthly_expense_rollup(*, customer: Customer) -> list[dict]:
    """Return chronological monthly expense totals grouped in SQL."""
    rows = (
        Expense.objects.filter(customer=customer)
        .annotate(month=TruncMonth("expense_date"))
        .values("month")
        .annotate(total=Sum("amount"))
        .order_by("month")
    )
    return [{"month": str(r["month"]), "total": str(r["total"])} for r in rows]
