# System Architecture – FinTechX

## 1. High-Level Architecture

```
+-------------------------------------------------------------------+
|               React 18 + TypeScript + Tailwind + Recharts         |
|          (5 Role Dashboards, Dark/Light Theme, Axios JWT)         |
+---------------------------------+---------------------------------+
                                  | HTTPS / REST JSON (/api/v1/*)
                                  v
+-------------------------------------------------------------------+
|                   Django 6.1 + Django REST Framework              |
|  SimpleJWT Auth | RBAC Permissions | drf-spectacular OpenAPI      |
|  AuditContextMiddleware (X-Request-ID trace correlation)          |
+--------+-----------------+--------------------+-------------------+
         |                 |                    |
         v                 v                    v
+----------------+ +---------------+ +------------------------------+
| Domain Service | | Local ML      | | Celery Worker & Beat         |
| Layer          | | Engine        | | - Scheduled Transfers (15m)  |
| - Atomic Tx    | | - Fraud RF    | | - Daily Interest Accrual     |
| - Idempotency  | | - IsoForest   | | - Daily GL Reconciliation    |
| - Double-Entry | | - GBR Credit  | | - Overdue EMI Penalties      |
|   Ledger       | | - KMeans Seg  | +--------------+---------------+
+--------+-------+ +-------+-------+                |
         |                 |                        v
         v                 v                +---------------+
+----------------------------------+        | Redis Broker  |
| PostgreSQL (Prod) / SQLite (Dev) |        | & Cache       |
+----------------------------------+        +---------------+
```

## 2. Clean Architecture Principles

- **Thin Views, Rich Service Layer**: REST ViewSets handle serialization and RBAC checks, delegating financial mutations to deterministic service classes (`BankingService`, `TransferService`, `LedgerService`, `LoanService`, `CardService`, `PaymentService`, `RiskFraudService`).
- **Concurrency & Atomicity**: Financial balance updates wrap `transaction.atomic()` around `select_for_update()` row locks. Multi-account transfers sort account UUIDs deterministically before locking to prevent deadlocks.
- **Monetary Precision**: All monetary fields use `DecimalField(decimal_places=2)` with `ROUND_HALF_UP` quantization (`apps.common.money`), plus integer minor-unit conversion helpers.
- **Double-Entry Invariant**: Every cash, transfer, loan, card, payment, refund, and interest event posts a balanced `LedgerJournal` verified by `LedgerService.post_journal` (`sum(debits) == sum(credits)`).
- **Zero External APIs**: All ML models train locally from reproducible synthetic NumPy/Pandas generators (`apps.ml_engine.synthetic_datasets`) and serialize to `backend/ml_models/*.joblib`.
