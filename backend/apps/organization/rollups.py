"""Annotated branch KPI rollup queries."""
from django.db.models import Count, DecimalField, Sum, Value
from django.db.models.functions import Coalesce

from apps.common.money import ZERO
from apps.organization.models import Branch


def aggregate_branch_kpis() -> list[dict]:
    """Compute employee count, customer count, and deposits per branch in one query."""
    dec_zero = Value(ZERO, output_field=DecimalField(max_digits=16, decimal_places=2))
    rows = Branch.objects.annotate(
        employees_total=Count("employees", distinct=True),
        customers_total=Count("customers", distinct=True),
        deposits_total=Coalesce(Sum("accounts__balance"), dec_zero),
    ).order_by("code")
    return [
        {
            "code": b.code,
            "name": b.name,
            "employees_total": b.employees_total,
            "customers_total": b.customers_total,
            "deposits_total": str(b.deposits_total),
        }
        for b in rows
    ]
