"""Tests for Double-Entry Accounting Ledger invariants and Financial Reconciliation."""
from decimal import Decimal

import pytest
from apps.accounts_auth.models import UserRole
from apps.banking.services import BankingService
from apps.common.exceptions import LedgerImbalanceError
from apps.ledger.models import EntrySide, LedgerAccount, ReconciliationStatus
from apps.ledger.services import JournalLeg, LedgerService, ReconciliationService
from apps.transfers.services import TransferService


@pytest.mark.ledger
@pytest.mark.django_db
class TestLedgerAndReconciliation:
    def test_balanced_journal_updates_gl_balances(self):
        journal = LedgerService.post_journal(
            event_type="TEST_CAPITAL_INJECTION",
            description="Vault deposit",
            legs=[
                JournalLeg("1000-CASH-VAULT", EntrySide.DEBIT, Decimal("5000.00"), "Cash"),
                JournalLeg("2000-CUSTOMER-DEPOSITS", EntrySide.CREDIT, Decimal("5000.00"), "Deposits"),
            ],
        )
        assert journal.total_amount == Decimal("5000.00")
        cash = LedgerAccount.objects.get(code="1000-CASH-VAULT")
        dep = LedgerAccount.objects.get(code="2000-CUSTOMER-DEPOSITS")
        assert cash.balance == Decimal("5000.00")
        assert dep.balance == Decimal("5000.00")

    def test_unbalanced_journal_raises_ledger_imbalance(self):
        with pytest.raises(LedgerImbalanceError):
            LedgerService.post_journal(
                event_type="BAD_JOURNAL",
                description="Mismatched sides",
                legs=[
                    JournalLeg("1000-CASH-VAULT", EntrySide.DEBIT, Decimal("500.00")),
                    JournalLeg("2000-CUSTOMER-DEPOSITS", EntrySide.CREDIT, Decimal("499.99")),
                ],
            )

    def test_single_leg_journal_rejected(self):
        with pytest.raises(LedgerImbalanceError):
            LedgerService.post_journal(
                event_type="ONE_LEG",
                description="Invalid single leg",
                legs=[JournalLeg("1000-CASH-VAULT", EntrySide.DEBIT, Decimal("100.00"))],
            )

    def test_reconciliation_matches_after_banking_operations(
        self, funded_account, second_customer_account, role_clients
    ):
        BankingService.deposit(account=funded_account, amount=Decimal("1000.00"))
        BankingService.withdraw(account=funded_account, amount=Decimal("250.00"))
        TransferService.execute_transfer(
            source_account=funded_account,
            destination_account_number=second_customer_account.account_number,
            amount=Decimal("400.00"),
            actor=funded_account.customer.user,
        )
        rec = ReconciliationService.run_reconciliation(notes="Post-transfer check")
        assert rec.status == ReconciliationStatus.MATCHED
        assert rec.total_debits == rec.total_credits
        assert rec.customer_subledger_total == rec.gl_deposits_total
        assert rec.variance_amount == Decimal("0.00")

        emp_client, _ = role_clients[UserRole.EMPLOYEE]
        api_res = emp_client.post("/api/v1/ledger/reconciliations/run/", {}, format="json")
        assert api_res.status_code == 201
        assert api_res.data["status"] == ReconciliationStatus.MATCHED
