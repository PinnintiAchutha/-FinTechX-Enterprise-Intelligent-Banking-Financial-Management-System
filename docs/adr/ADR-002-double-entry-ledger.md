# ADR-002: Strict Double-Entry Accounting Ledger

## Status
Accepted

## Context
Updating customer `BankAccount.balance` alone makes auditing bank-wide liabilities, vault cash, loan receivables, and fee/interest revenue error-prone.

## Decision
Every monetary mutation posts a balanced `LedgerJournal` through `LedgerService.post_journal`, enforcing `sum(debits) == sum(credits)` and `sum(debits) > 0` or raising `LedgerImbalanceError` inside `transaction.atomic()`.

## Consequences
Automated `ReconciliationService.run_reconciliation()` continuously proves general-ledger vs. customer sub-ledger equality (`variance == 0.00`).
