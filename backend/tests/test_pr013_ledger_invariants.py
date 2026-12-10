"""Tests for ledger double-entry invariant auditor (PR 013)."""
from decimal import Decimal

import pytest
from apps.ledger.invariants import (
    find_unbalanced_journals,
    total_ledger_entries_count,
    verify_journal_balance,
)
from apps.ledger.models import EntrySide
from apps.ledger.services import JournalLeg, LedgerService


@pytest.mark.django_db
def test_ledger_invariant_auditor():
    journal = LedgerService.post_journal(
        event_type="INVARIANT_AUDIT_TEST",
        description="Verify invariant scanner",
        legs=[
            JournalLeg("1000-CASH-VAULT", EntrySide.DEBIT, Decimal("250.00")),
            JournalLeg("2000-CUSTOMER-DEPOSITS", EntrySide.CREDIT, Decimal("250.00")),
        ],
    )
    ok, delta = verify_journal_balance(journal)
    assert ok is True
    assert delta == Decimal("0.00")
    assert find_unbalanced_journals() == []
    assert total_ledger_entries_count() >= 2
