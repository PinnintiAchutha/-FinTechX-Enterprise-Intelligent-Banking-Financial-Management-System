# Changelog – FinTechX

## [1.0.0] - 2026-12-10
### Added
- Custom `User` model with JWT auth, account lockout, simulated MFA, and 5 RBAC roles (`CUSTOMER`, `EMPLOYEE`, `BRANCH_MANAGER`, `RISK_ANALYST`, `ADMIN`).
- Organization (`Branch`, `Employee`) and Customer/KYC Verification simulation modules.
- Core Banking (`BankAccount`, Savings, Current, Fixed Deposits, Recurring Deposits, daily interest accrual, ReportLab PDF statements).
- Atomic Money Transfer Engine with row locking, idempotency protection, beneficiaries, transaction ledger, and Celery scheduled transfers.
- Double-Entry General Ledger (`LedgerAccount`, `LedgerJournal`, `LedgerEntry`) and automated sub-ledger `ReconciliationRecord` engine.
- Loan Management (`LoanProduct`, `LoanApplication`, `Loan`, `EMISchedule`) and reducing-balance EMI Calculator.
- Simulated Debit/Credit Cards, Payment Gateway Checkout, and Partial/Full Refund Management.
- Personal Finance (`Budget`, `Expense`) with threshold alert notifications.
- Local Scikit-learn ML Engine (`FraudMLService`, `CreditRiskService`, `LoanEligibilityService`, `CustomerSegmentationService`, `PersonalizedBudgetRecommender`) trained on synthetic datasets.
- Role-specific Analytics Dashboards, Audit Logs, Notifications, and Support Tickets.
- React 18 + TypeScript + Tailwind CSS + Recharts frontend with Dark/Light themes and 15+ full pages.
- Docker, Docker Compose, Nginx, GitHub Actions CI/CD, 626+ automated tests, and full documentation suite.
