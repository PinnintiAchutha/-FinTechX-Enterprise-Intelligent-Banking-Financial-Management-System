# Project Overview – FinTechX

## 1. Mission & Scope

FinTechX models an end-to-end digital banking enterprise featuring 33 banking modules across retail banking, corporate branch management, double-entry accounting, AI-assisted underwriting & fraud detection, and multi-persona executive dashboards.

## 2. Implemented Banking Modules

| # | Module | Backend App | Frontend View |
|---|--------|-------------|---------------|
| 1–2 | Authentication & RBAC | `apps.accounts_auth` | `LoginPage`, `RegisterPage`, `Layout` |
| 3–4 | Customer & KYC Simulation | `apps.customers` | `ProfilePage`, `KYCReviewPage` |
| 5–9 | Savings, Current, FD, RD, Statements | `apps.banking` | `AccountsPage`, `StatementsPage` |
| 10–13 | Transfers, Beneficiaries, History, Scheduled | `apps.transfers` | `TransfersPage`, `BeneficiariesPage` |
| 14–16 | Loans, EMI Calculator, Credit Score | `apps.loans`, `apps.risk_fraud` | `LoansPage`, `CreditInsightsPage` |
| 17–18 | Fraud Detection & Risk Assessment | `apps.risk_fraud`, `apps.ml_engine` | `FraudCompliancePage`, `DashboardPage` |
| 19–21 | Budgets, Expenses, Financial Analytics | `apps.finance`, `apps.analytics` | `BudgetsExpensesPage`, `DashboardPage` |
| 22–23 | Payment Gateway & Refunds | `apps.payments` | `PaymentsRefundsPage` |
| 24 | Debit/Credit Card Simulation | `apps.cards` | `CardsPage` |
| 25–26 | Notifications & Customer Support | `apps.operations` | `NotificationsPage`, `SupportPage` |
| 27–30 | Employees, Branches, Admin, Audit Logs | `apps.organization`, `apps.operations` | `OrganizationPage`, `LedgerReconciliationPage` |
| 31–33 | Double-Entry Ledger, Reconciliation, Compliance | `apps.ledger`, `apps.risk_fraud` | `LedgerReconciliationPage`, `FraudCompliancePage` |

## 3. Personas & Dashboards

1. **Customer**: Liquidity overview, 30-day cash flow charts, spending breakdown, AI credit score, self-service transfers, loans, cards, budgets, statements, and support.
2. **Employee**: Operational queues for pending KYC reviews, pending loan applications, open support tickets, and daily transaction volume.
3. **Branch Manager**: Multi-branch deposit vs. target performance, employee headcounts, and branch creation/management.
4. **Risk Analyst**: Fraud alert investigation queue, severity breakdown, customer risk tier distribution, and AML compliance reporting.
5. **System Administrator**: Bank-wide deposits, loan book, General Ledger Chart of Accounts balances, user role management, and reconciliation control.
