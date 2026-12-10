# Testing Guide – FinTechX

## 1. Backend Automated Tests (Pytest + Factory Boy + Coverage.py)
```bash
cd backend
python -m pytest --cov=apps --cov=config --cov-report=term-missing
```
Test suites cover:
- `tests/test_common_money_utils.py`: Decimal rounding, minor units, masking, references
- `tests/test_auth_rbac.py`: JWT registration, lockout, simulated MFA, RBAC 5-role matrix
- `tests/test_organization_customers.py`: Branch/employee onboarding, KYC workflows
- `tests/test_banking_deposits.py`: Savings/Current/FD/RD, interest accrual, ReportLab PDF export
- `tests/test_transfers_idempotency.py`: Deadlock-safe transfers, idempotency replay/conflict, scheduled Celery payouts
- `tests/test_ledger_reconciliation.py`: Double-entry `Debit == Credit` invariants & sub-ledger reconciliation
- `tests/test_loans_emi.py`: Reducing-balance EMI math, underwriting, disbursement, repayment, overdue penalties
- `tests/test_cards_payments.py`: Debit/credit cards, PIN/freeze controls, payment gateway & refunds
- `tests/test_finance_operations.py`: Budgets, alert thresholds, expenses, support tickets, audit logs
- `tests/test_ml_risk_compliance.py`: Synthetic datasets, Joblib training, Fraud/Credit/Loan/Segment ML, AML compliance
- `tests/test_api_comprehensive_matrix.py` & `tests/test_domain_validation_matrix.py`: Exhaustive validation & API matrix
- `tests/test_e2e_workflows.py`: Multi-step customer-to-reconciliation end-to-end API flow

## 2. Frontend Component Tests (Vitest + React Testing Library)
```bash
cd frontend
npm test
```

## 3. End-to-End Browser Tests (Playwright)
Start both backend (`python manage.py runserver`) and frontend (`npm run dev`), then run:
```bash
cd frontend
npx playwright test
```

## 4. Linting & Formatting
```bash
python -m ruff check backend
python -m black --check backend
cd frontend && npm run lint
```
