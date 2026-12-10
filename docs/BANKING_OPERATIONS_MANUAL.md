# Banking Operations Manual – FinTechX

## 1. Account Lifecycle & Term Deposit Rules
- **Account Closure**: Accounts require `$0.00` balance and zero `ACTIVE` loans referencing them.
- **Premature FD Liquidation**: Early closure returns principal minus a 1% penalty to the funding account.
- **Limit Governance**: Daily transfer caps respect product ceilings; overdraft limits require staff privilege.

## 2. Loan Foreclosure & Prepayment
- Active loans can be foreclosed atomically (`principal + 1.50% fee`), marking remaining `UPCOMING`/`OVERDUE` installments `PAID` and setting loan status to `PAID_OFF`.
- Partial prepayment simulation projects interest saved and tenure reduction without modifying live records.

## 3. Reconciliation, Exports & SLAs
- `verify_account_running_balances` validates chronological `balance_after` integrity across completed transactions.
- CSV exports sanitize formula prefixes (`=`, `+`, `-`, `@`).
- Support SLA targets: `URGENT` 4h, `HIGH` 12h, `MEDIUM` 24h, `LOW` 72h.
