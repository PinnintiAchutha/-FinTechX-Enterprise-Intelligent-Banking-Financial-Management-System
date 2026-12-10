"""Ledger invariant auditor verifying balanced journals and entry consistency."""
from decimal import Decimal

from apps.common.money import ZERO, to_decimal
from apps.ledger.models import EntrySide, LedgerEntry, LedgerJournal


def verify_journal_balance(journal: LedgerJournal) -> tuple[bool, Decimal]:
    """Return (is_balanced, delta) for a single LedgerJournal."""
    debits = ZERO
    credits = ZERO
    for entry in journal.entries.all():
        if entry.side == EntrySide.DEBIT:
            debits += entry.amount
        else:
            credits += entry.amount
    delta = abs(to_decimal(debits) - to_decimal(credits))
    return delta == ZERO and debits > ZERO, delta


def find_unbalanced_journals() -> list[str]:
    """Scan all LedgerJournals and return references of any imbalanced journals."""
    broken = []
    for j in LedgerJournal.objects.prefetch_related("entries").all():
        ok, _ = verify_journal_balance(j)
        if not ok:
            broken.append(j.journal_reference)
    return broken


def total_ledger_entries_count() -> int:
    return LedgerEntry.objects.count()
