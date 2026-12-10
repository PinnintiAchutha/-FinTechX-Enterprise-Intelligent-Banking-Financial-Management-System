# API Documentation – FinTechX

Interactive OpenAPI 3.0 documentation is served live at `/api/docs/` and `/api/schema/`.

## Authentication & RBAC (`/api/v1/auth/`)
- `POST /register/` — Register customer account & issue JWT pair
- `POST /login/` — Authenticate with email/password (+ optional simulated MFA OTP)
- `POST /refresh/` — Rotate refresh & access JWT
- `POST /logout/` — Blacklist refresh token
- `GET, PATCH /me/` — Retrieve or update current user profile, theme, and MFA toggle
- `POST /change-password/` — Update password
- `GET, POST, PATCH /users/` — Admin-only user directory and role management

## Organization & Customers (`/api/v1/organization/`, `/api/v1/customers/`)
- `GET, POST /organization/branches/` — List/create branches (Manager/Admin write)
- `GET /organization/employees/`, `POST /organization/employees/onboard/` — Staff directory & onboarding
- `GET, PATCH /customers/profiles/me/` — Customer profile management
- `GET, POST /customers/kyc/`, `POST /customers/kyc/{id}/review/` — Submit & review simulated KYC documents

## Core Banking & Transfers (`/api/v1/banking/`, `/api/v1/transfers/`)
- `GET, POST /banking/accounts/` — List/open Savings & Current accounts
- `POST /banking/accounts/{id}/deposit/` & `/withdraw/` — Atomic cash operations
- `POST /banking/accounts/open-fixed-deposit/` & `/open-recurring-deposit/` — Term deposit booking
- `POST /banking/accounts/{id}/pay-rd-installment/` — Pay next RD installment
- `POST /banking/accounts/{id}/freeze/` & `/unfreeze/` — Staff account freeze controls
- `POST /banking/accounts/{id}/generate-statement/` & `GET /banking/statements/{id}/pdf/` — Statement snapshot + PDF download
- `POST /transfers/execute/` — Atomic, idempotent, ML-fraud-screened transfer
- `GET /transfers/transactions/` — Searchable, filterable, paginated ledger
- `GET, POST, DELETE /transfers/beneficiaries/` — Saved beneficiaries
- `GET, POST /transfers/scheduled/`, `POST .../toggle-pause/`, `POST .../process-due/` — Recurring transfers

## Ledger, Loans, Cards, Payments & Finance
- `GET /ledger/accounts/`, `GET /ledger/journals/`, `GET /ledger/reconciliations/`, `POST /ledger/reconciliations/run/`
- `POST /loans/emi-calculator/`, `GET /loans/products/`, `GET, POST /loans/applications/`, `POST .../decide/`, `GET /loans/active/`, `POST .../pay-emi/`
- `GET, POST /cards/`, `POST .../freeze/`, `/unfreeze/`, `/block/`, `/controls/`, `/change-pin/`, `/charge/`, `/repay/`
- `GET, POST /payments/gateway/`, `POST .../refund/`, `GET /payments/refunds/`
- `GET, POST /finance/budgets/`, `GET /finance/budgets/summary/`, `GET, POST /finance/expenses/`, `GET /finance/expenses/category-breakdown/`

## Risk, ML Insights, Operations & Analytics
- `GET /risk/ml-insights/` — Credit score, risk assessment, budget recommendations, and model metrics
- `GET /risk/fraud-alerts/`, `POST /risk/fraud-alerts/{id}/resolve/`
- `POST /risk/credit-scores/predict/`, `POST /risk/assessments/run/`
- `GET /risk/compliance/`, `POST /risk/compliance/generate/`
- `GET /operations/notifications/`, `POST .../mark-read/`, `POST .../mark-all-read/`
- `GET, POST /operations/support-tickets/`, `POST .../reply/`, `POST .../resolve/`
- `GET /operations/audit-logs/`
- `GET /analytics/dashboard/` (auto-dispatches by authenticated role) + role-specific endpoints
