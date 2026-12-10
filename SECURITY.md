# Security Policy & Threat Model – FinTechX

## 1. Simulation Boundary
FinTechX is strictly a simulated banking environment. No real bank rails, payment processors, or paid external APIs are integrated.

## 2. Authentication & Session Controls
- Passwords hashed with Django PBKDF2/Argon2-compatible hashers and validated against length/similarity/common rules.
- Account lockout triggers after 5 consecutive failed logins (`LOCKOUT_MINUTES = 15`).
- JWT access tokens (`60m`) and rotating refresh tokens (`7d`) with blacklisting on rotation and logout.
- Optional simulated 6-digit MFA OTP challenge before JWT issuance.

## 3. Role-Based Access Control (RBAC)
- `CUSTOMER`: Scoped strictly to own customer profile, accounts, cards, loans, budgets, expenses, notifications, and tickets.
- `EMPLOYEE`: Operations queue (KYC review, loan approval/disbursement, account freeze/unfreeze, support resolution).
- `BRANCH_MANAGER`: Branch & employee onboarding plus regional analytics.
- `RISK_ANALYST`: Fraud alert resolution, risk assessments, and AML compliance reports.
- `ADMIN`: User role management, system analytics, and full operational oversight.

## 4. Financial Integrity & Concurrency Controls
- All monetary columns use `DecimalField(decimal_places=2)` with `ROUND_HALF_UP`.
- Multi-account transfers lock `BankAccount` rows via `select_for_update()` in deterministic UUID order inside `transaction.atomic()`.
- `IdempotencyRecord` and unique `idempotency_key` prevent duplicate transfers/payments on retries.
- Double-entry `LedgerService.post_journal` enforces `sum(debits) == sum(credits)`.
