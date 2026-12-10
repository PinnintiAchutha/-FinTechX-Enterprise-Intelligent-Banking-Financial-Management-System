# FinTechX – Enterprise Intelligent Banking & Financial Management System

FinTechX is a simulated enterprise core banking, double-entry accounting ledger, loan & EMI management, payment gateway, card lifecycle, and local Scikit-learn AI/ML risk platform built with **Django 6 / DRF**, **PostgreSQL**, **Redis**, **Celery**, **React 18 / TypeScript / Tailwind CSS / Recharts**, and **Docker**.

> **Simulation Notice**: All accounts, transactions, cards, payment gateway captures, KYC checks, and credit scores operate strictly on simulated data. FinTechX never connects to real bank accounts or external paid APIs.

## Key Capabilities

- **Core Banking & Deposits**: Savings, Current, Fixed Deposits (FD), Recurring Deposits (RD), interest accrual, freeze/unfreeze controls, and ReportLab PDF account statements.
- **Atomic Transfers & Ledger**: Row-locked (`select_for_update`), deadlock-ordered transfers with idempotency keys, scheduled Celery transfers, strict `Debit == Credit` double-entry General Ledger, and automated sub-ledger reconciliation.
- **Loans & EMI Engine**: Configurable loan products, reducing-balance EMI amortization calculator, ML loan eligibility scoring, disbursement, EMI repayments, and overdue penalty processing.
- **Cards, Payments & Finance**: Virtual Debit/Credit card issuance, PIN & channel controls, simulated payment gateway & partial/full refunds, monthly category budgets, expense tracking, and threshold alerts.
- **Local AI / ML Risk Engine**: RandomForest Fraud Classifier, IsolationForest Anomaly Detector, GradientBoosting Credit Score Regressor, LogisticRegression Default Risk Classifier, K-Means Customer Segmenter, and Personalized Budget Recommender trained on local synthetic datasets (`.joblib`).
- **5 Role-Based Dashboards**: Tailored views and RBAC permissions for `CUSTOMER`, `EMPLOYEE`, `BRANCH_MANAGER`, `RISK_ANALYST`, and `ADMIN`.

## Quick Start

```bash
# Backend
cd backend
python manage.py migrate
python manage.py train_ml_models
python manage.py seed_demo_data
python manage.py runserver

# Frontend
cd frontend
npm install
npm run dev
```

Demo login accounts (password: `FinTechX@2026!`):
- `customer@fintechx.demo`
- `employee@fintechx.demo`
- `manager@fintechx.demo`
- `analyst@fintechx.demo`
- `admin@fintechx.demo`

## Documentation Index

- [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md)
- [SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md)
- [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md)
- [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
- [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md)
- [TESTING_GUIDE.md](TESTING_GUIDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CHANGELOG.md](CHANGELOG.md)
- [GITHUB_PR_PLAN.md](GITHUB_PR_PLAN.md)
- [DEVELOPMENT_PROGRESS.md](DEVELOPMENT_PROGRESS.md)
- [FINAL_PROJECT_REPORT.md](FINAL_PROJECT_REPORT.md)
