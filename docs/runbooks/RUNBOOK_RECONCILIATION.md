# Runbook: Daily Ledger & Statement Reconciliation

## Purpose
Verify double-entry accounting invariants and reconcile operational account balances against immutable ledger entries and transaction histories.

## Preconditions
- Python virtual environment active inside `backend/`.
- No unapplied Django migrations (`python manage.py makemigrations --check --dry-run`).

## Verification Steps
1. Run invariant checks across accounts and journal postings:
   - Use `apps/ledger/invariants.py` and `apps/ledger/trial_balance.py` to assert balanced debits vs. credits across every `JournalEntry`.
2. Reconcile running statement balances:
   - Execute `verify_account_running_balances` (`apps/banking/statement_reconcile.py`) against active savings/current accounts.
3. Review discrepancies in `ReconciliationRecord` (`apps/ledger/models.py`):
   - Quarantine mismatched reference IDs before clearing daily settlement batches.

## Escalation
- Any unbalanced `JournalEntry` blocks end-of-day close and must be audited via `AuditLog` correlation IDs.
