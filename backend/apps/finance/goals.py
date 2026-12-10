"""Financial savings goal projection and monthly pace calculators."""
import math
from decimal import Decimal

from apps.common.money import ZERO, ensure_positive_amount, to_decimal


def compute_goal_projection(
    *, target_amount: Decimal | str, current_saved: Decimal | str, monthly_contribution: Decimal | str
) -> dict:
    """Compute remaining amount, completion percentage, and months to reach goal."""
    target = ensure_positive_amount(target_amount, "Target amount")
    saved = max(ZERO, to_decimal(current_saved))
    contrib = ensure_positive_amount(monthly_contribution, "Monthly contribution")

    remaining = to_decimal(max(ZERO, target - saved))
    months_remaining = 0 if remaining == ZERO else math.ceil(float(remaining / contrib))
    progress_pct = min(100.0, round(float((saved / target) * Decimal("100")), 2))
    return {
        "target_amount": target,
        "current_saved": saved,
        "remaining_amount": remaining,
        "progress_percent": progress_pct,
        "estimated_months_remaining": months_remaining,
    }
