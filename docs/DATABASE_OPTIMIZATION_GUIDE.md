# Database Optimization & Performance Guide – FinTechX

## 1. Composite Indexes
- `Transaction`: `(account, transaction_type, created_at)` accelerates filtered statement and history queries.
- `AuditLog`: `(actor, created_at)` accelerates per-user audit investigations.
- `Notification`: `(user, is_read, created_at)` accelerates unread inbox badge queries.
- `EMISchedule`: `(status, due_date)` accelerates daily Celery overdue installment scans.
- `FraudAlert`: `(customer, status)` accelerates customer risk tier evaluations.

## 2. Query & Memory Optimization
- Use `select_related` and `prefetch_related` on ViewSets and `get_customer_360_snapshot` to avoid N+1 query storms.
- Use `only()` + `iterator(chunk_size=200)` in batch accrual/reporting jobs.
- Push sums, counts, and monthly rollups to SQL via `Coalesce(Sum(...))` and `TruncMonth`.
- Enforce deterministic UUID lock ordering in `TransferService.execute_transfer` to prevent PostgreSQL deadlocks.
