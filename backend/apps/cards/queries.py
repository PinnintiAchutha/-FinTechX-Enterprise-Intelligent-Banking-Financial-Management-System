"""Aggregated credit utilization and active card summary queries."""
from decimal import Decimal

from django.db.models import DecimalField, Sum, Value
from django.db.models.functions import Coalesce

from apps.cards.models import Card, CardStatus, CardType
from apps.common.money import ZERO, to_decimal
from apps.customers.models import Customer


def get_customer_card_utilization(customer: Customer) -> dict:
    """Compute total credit limit, used balance, and utilization percentage in SQL."""
    dec_zero = Value(ZERO, output_field=DecimalField(max_digits=14, decimal_places=2))
    credit_qs = Card.objects.filter(
        customer=customer, card_type=CardType.CREDIT, status=CardStatus.ACTIVE
    )
    agg = credit_qs.aggregate(
        total_limit=Coalesce(Sum("credit_limit"), dec_zero),
        total_used=Coalesce(Sum("outstanding_credit_balance"), dec_zero),
    )
    limit = to_decimal(agg["total_limit"])
    used = to_decimal(agg["total_used"])
    util_pct = round(float((used / limit) * Decimal("100")), 2) if limit > ZERO else 0.0
    return {
        "active_credit_cards": credit_qs.count(),
        "total_credit_limit": limit,
        "total_credit_used": used,
        "utilization_percent": util_pct,
    }
