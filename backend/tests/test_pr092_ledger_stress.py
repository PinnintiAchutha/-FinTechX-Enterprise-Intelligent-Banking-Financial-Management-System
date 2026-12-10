"""Multi-operation ledger stress test verifying zero variance across 20+ mutations (PR 092)."""
from decimal import Decimal

import pytest
from apps.accounts_auth.models import UserRole
from apps.banking.services import BankingService
from apps.cards.models import CardNetwork, CardType
from apps.cards.services import CardService
from apps.ledger.models import ReconciliationStatus
from apps.ledger.services import ReconciliationService
from apps.ledger.statement_reconcile import verify_account_running_balances
from apps.payments.services import PaymentService
from apps.transfers.services import TransferService


@pytest.mark.ledger
@pytest.mark.django_db
def test_multi_operation_ledger_zero_variance(funded_account, second_customer_account, role_clients):
    for i in range(5):
        BankingService.deposit(account=funded_account, amount=Decimal("250.00"), description=f"Dep {i}")
        BankingService.withdraw(account=funded_account, amount=Decimal("75.00"), description=f"Wdr {i}")
        TransferService.execute_transfer(
            source_account=funded_account,
            destination_account_number=second_customer_account.account_number,
            amount=Decimal("100.00"),
            actor=funded_account.customer.user,
        )

    card = CardService.issue_card(
        customer=funded_account.customer,
        account=funded_account,
        card_type=CardType.DEBIT,
        network=CardNetwork.VISA,
        pin="7391",
    )
    CardService.charge_card(card=card, amount=Decimal("120.00"), merchant_name="StressMart")

    pay = PaymentService.process_gateway_payment(
        customer=funded_account.customer,
        account=funded_account,
        merchant_name="CloudNet",
        merchant_category="UTILITIES",
        amount=Decimal("80.00"),
        actor=funded_account.customer.user,
    )
    _, emp = role_clients[UserRole.EMPLOYEE]
    PaymentService.process_refund(payment=pay, amount=Decimal("30.00"), reason="Partial", processed_by=emp)

    rec = ReconciliationService.run_reconciliation(notes="Stress verification")
    assert rec.status == ReconciliationStatus.MATCHED
    assert rec.variance_amount == Decimal("0.00")
    assert verify_account_running_balances(funded_account)["is_consistent"] is True
