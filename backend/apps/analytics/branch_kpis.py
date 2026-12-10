"""Branch deposit target attainment percentage calculator."""
from decimal import Decimal

from django.db.models import DecimalField, Sum, Value
from django.db.models.functions import Coalesce

from apps.common.money import ZERO
from apps.organization.models import Branch


def compute_branch_target_attainment() -> list[dict]:
    """Compute each branch's actual deposits vs monthly target volume percentage."""
    dec_zero = Value(ZERO, output_field=DecimalField(max_digits=16, decimal_places=2))
    branches = Branch.objects.annotate(
        actual_deposits=Coalesce(Sum("accounts__balance"), dec_zero)
    ).order_by("code")
    results = []
    for b in branches:
        target = b.monthly_target_volume or Decimal("1.00")
        pct = round(float((b.actual_deposits / target) * Decimal("100")), 2) if target > ZERO else 0.0
        results.append(
            {
                "code": b.code,
                "name": b.name,
                "actual_deposits": float(b.actual_deposits),
                "monthly_target": float(target),
                "attainment_percent": pct,
            }
        )
    return results
