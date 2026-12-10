"""Tests for Simulated Debit/Credit Cards, Payment Gateway, and Refunds."""
from decimal import Decimal

import pytest
from apps.accounts_auth.services import AuthService
from apps.cards.models import CardNetwork, CardStatus, CardType
from apps.cards.services import CardService
from apps.common.exceptions import InsufficientFundsError, ValidationDomainError
from apps.payments.models import PaymentStatus
from apps.payments.services import PaymentService


@pytest.mark.django_db
class TestCardsAndPayments:
    def test_debit_card_issue_freeze_and_charge(self, customer_profile, funded_account):
        card = CardService.issue_card(
            customer=customer_profile,
            account=funded_account,
            card_type=CardType.DEBIT,
            network=CardNetwork.VISA,
            pin="1234",
        )
        assert card.card_number_masked.startswith("4***")

        CardService.change_pin(card=card, current_pin="1234", new_pin="5678")
        CardService.set_status(card=card, status=CardStatus.FROZEN)
        with pytest.raises(ValidationDomainError):
            CardService.charge_card(card=card, amount=Decimal("50.00"), merchant_name="Test")

        CardService.set_status(card=card, status=CardStatus.ACTIVE)
        tx = CardService.charge_card(
            card=card, amount=Decimal("150.00"), merchant_name="Grocery Store", category="GROCERIES"
        )
        funded_account.refresh_from_db()
        assert funded_account.balance == Decimal("19850.00")
        assert tx.amount == Decimal("150.00")

    def test_credit_card_charge_limit_and_repayment(self, customer_profile, funded_account):
        card = CardService.issue_card(
            customer=customer_profile,
            account=funded_account,
            card_type=CardType.CREDIT,
            network=CardNetwork.MASTERCARD,
            pin="2468",
            daily_limit=Decimal("3000.00"),
            credit_limit=Decimal("2000.00"),
        )
        CardService.charge_card(card=card, amount=Decimal("750.00"), merchant_name="ElectroShop")
        card.refresh_from_db()
        assert card.outstanding_credit_balance == Decimal("750.00")

        with pytest.raises(InsufficientFundsError):
            CardService.charge_card(card=card, amount=Decimal("1500.00"), merchant_name="Luxury")

        CardService.repay_credit_card(card=card, amount=Decimal("750.00"))
        card.refresh_from_db()
        funded_account.refresh_from_db()
        assert card.outstanding_credit_balance == Decimal("0.00")
        assert funded_account.balance == Decimal("19250.00")

    def test_blocked_card_cannot_be_reactivated(self, customer_profile, funded_account):
        card = CardService.issue_card(customer=customer_profile, account=funded_account)
        CardService.set_status(card=card, status=CardStatus.BLOCKED)
        with pytest.raises(ValidationDomainError):
            CardService.set_status(card=card, status=CardStatus.ACTIVE)

    def test_payment_gateway_partial_and_full_refunds(self, customer_profile, funded_account):
        payment = PaymentService.process_gateway_payment(
            customer=customer_profile,
            account=funded_account,
            merchant_name="CloudSuite",
            merchant_category="UTILITIES",
            amount=Decimal("200.00"),
            idempotency_key="pgw-test-001",
            actor=customer_profile.user,
        )
        # Idempotent replay returns same object
        replay = PaymentService.process_gateway_payment(
            customer=customer_profile,
            account=funded_account,
            merchant_name="CloudSuite",
            merchant_category="UTILITIES",
            amount=Decimal("200.00"),
            idempotency_key="pgw-test-001",
            actor=customer_profile.user,
        )
        assert payment.id == replay.id
        funded_account.refresh_from_db()
        assert funded_account.balance == Decimal("19800.00")

        PaymentService.process_refund(
            payment=payment, amount=Decimal("75.00"), reason="Partial service credit"
        )
        payment.refresh_from_db()
        assert payment.status == PaymentStatus.PARTIALLY_REFUNDED

        with pytest.raises(ValidationDomainError):
            PaymentService.process_refund(
                payment=payment, amount=Decimal("150.00"), reason="Over-refund"
            )

        PaymentService.process_refund(
            payment=payment, amount=Decimal("125.00"), reason="Remaining refund"
        )
        payment.refresh_from_db()
        funded_account.refresh_from_db()
        assert payment.status == PaymentStatus.REFUNDED
        assert funded_account.balance == Decimal("20000.00")

    def test_cards_and_payments_api_roundtrip(self, api_client, funded_account):
        tokens = AuthService.issue_tokens(funded_account.customer.user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")

        c_res = api_client.post(
            "/api/v1/cards/",
            {"account_id": str(funded_account.id), "card_type": "DEBIT", "network": "VISA", "pin": "9988"},
            format="json",
        )
        assert c_res.status_code == 201
        card_id = c_res.data["id"]

        chg_res = api_client.post(
            f"/api/v1/cards/{card_id}/charge/",
            {"amount": "45.00", "merchant_name": "CoffeeHouse", "category": "DINING"},
            format="json",
        )
        assert chg_res.status_code == 201

        p_res = api_client.post(
            "/api/v1/payments/gateway/",
            {
                "account_id": str(funded_account.id),
                "merchant_name": "StreamFlix",
                "merchant_category": "ENTERTAINMENT",
                "amount": "20.00",
                "idempotency_key": "api-pay-01",
            },
            format="json",
        )
        assert p_res.status_code == 201
        r_res = api_client.post(
            f"/api/v1/payments/gateway/{p_res.data['id']}/refund/",
            {"amount": "20.00", "reason": "Cancelled"},
            format="json",
        )
        assert r_res.status_code == 201
