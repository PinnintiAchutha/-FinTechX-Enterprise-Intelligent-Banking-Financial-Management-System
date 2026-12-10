"""Tests for aggregated credit card utilization queries (PR 043)."""
from decimal import Decimal

import pytest
from apps.cards.models import CardNetwork, CardType
from apps.cards.queries import get_customer_card_utilization
from apps.cards.services import CardService


@pytest.mark.django_db
def test_customer_card_utilization_query(customer_profile, funded_account):
    card = CardService.issue_card(
        customer=customer_profile,
        account=funded_account,
        card_type=CardType.CREDIT,
        network=CardNetwork.VISA,
        pin="7391",
        credit_limit=Decimal("4000.00"),
    )
    CardService.charge_card(card=card, amount=Decimal("1000.00"), merchant_name="TechStore")
    util = get_customer_card_utilization(customer_profile)
    assert util["active_credit_cards"] == 1
    assert util["total_credit_limit"] == Decimal("4000.00")
    assert util["total_credit_used"] == Decimal("1000.00")
    assert util["utilization_percent"] == 25.0
