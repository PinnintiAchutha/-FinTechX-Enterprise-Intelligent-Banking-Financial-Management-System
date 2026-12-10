# Database Schema – FinTechX

All core models inherit from `UUIDTimeStampedModel` (`id` UUID4 primary key, `created_at`, `updated_at`).

## Entity Relationship Summary

| Model | App | Key Columns & Constraints |
|-------|-----|---------------------------|
| `User` | `accounts_auth` | `email` (unique), `username` (unique), `role` (5 choices), `mfa_enabled`, `failed_login_attempts`, `locked_until` |
| `MFAChallenge` | `accounts_auth` | FK `user`, 6-digit `code`, `expires_at`, `is_used` |
| `Branch` | `organization` | `code` (unique), `ifsc_or_routing` (unique), FK `manager` (`User`), `monthly_target_volume` |
| `Employee` | `organization` | OneToOne `user`, `employee_code` (unique), FK `branch`, `department`, `designation` |
| `Customer` | `customers` | OneToOne `user`, `customer_number` (unique), FK `branch`, `kyc_status`, `risk_tier`, `segment_label` |
| `KYCDocument` | `customers` | FK `customer`, `document_type`, `document_number`, `verification_status`, `simulated_match_score` |
| `BankAccount` | `banking` | FK `customer`, FK `branch`, `account_number` (unique), `account_type`, `balance`, `overdraft_limit`, `status` |
| `FixedDepositDetail` | `banking` | OneToOne `account`, FK `source_account`, `principal_amount`, `tenure_months`, `maturity_date`, `maturity_amount` |
| `RecurringDepositDetail` | `banking` | OneToOne `account`, FK `source_account`, `monthly_installment`, `installments_paid`, `next_due_date` |
| `AccountStatement` | `banking` | FK `account`, `statement_number` (unique), `period_start`, `period_end`, `opening_balance`, `closing_balance` |
| `Beneficiary` | `transfers` | FK `customer`, `account_number`, unique `(customer, account_number)` |
| `Transaction` | `transfers` | `reference` (unique), FK `account`, FK `counterparty_account`, `transaction_type`, `amount`, `balance_after`, `idempotency_key` (unique) |
| `IdempotencyRecord` | `transfers` | `key` (unique), FK `user`, `request_hash`, `response_body` |
| `ScheduledTransfer` | `transfers` | FK `source_account`, `destination_account_number`, `frequency`, `next_run_at`, `status` |
| `LedgerAccount` | `ledger` | `code` (unique), `name`, `category` (`ASSET`/`LIABILITY`/`EQUITY`/`REVENUE`/`EXPENSE`), `balance` |
| `LedgerJournal` | `ledger` | `journal_reference` (unique), `event_type`, `total_amount`, `related_reference` |
| `LedgerEntry` | `ledger` | FK `journal`, FK `ledger_account`, `side` (`DEBIT`/`CREDIT`), `amount` |
| `ReconciliationRecord` | `ledger` | `run_reference` (unique), `total_debits`, `total_credits`, `customer_subledger_total`, `gl_deposits_total`, `variance_amount`, `status` |
| `LoanProduct` | `loans` | `code` (unique), `min_amount`, `max_amount`, `annual_interest_rate` |
| `LoanApplication` | `loans` | `application_number` (unique), FK `customer`, FK `product`, `ml_eligibility_score`, `status` |
| `Loan` | `loans` | `loan_number` (unique), OneToOne `application`, `principal_amount`, `emi_amount`, `outstanding_principal`, `status` |
| `EMISchedule` | `loans` | FK `loan`, `installment_number`, `due_date`, `principal_component`, `interest_component`, `penalty_amount`, `status` |
| `Card` | `cards` | FK `customer`, FK `account`, `card_token` (unique), `card_type`, `network`, `status`, `daily_limit`, `credit_limit`, `pin_hash` |
| `PaymentGatewayTransaction` | `payments` | `payment_reference` (unique), FK `customer`, FK `account`, `amount`, `refunded_amount`, `status` |
| `Refund` | `payments` | `refund_reference` (unique), FK `payment`, `amount`, `status` |
| `Budget` | `finance` | FK `customer`, `category`, `month`, `year`, `limit_amount`, unique `(customer, category, month, year)` |
| `Expense` | `finance` | FK `customer`, FK `account`, `category`, `merchant`, `amount`, `expense_date` |
| `FraudAlert` | `risk_fraud` | `alert_reference` (unique), FK `customer`, FK `account`, `risk_score`, `severity`, `status` |
| `CreditScoreRecord` | `risk_fraud` | FK `customer`, `score`, `credit_band`, `default_probability`, `factors` |
| `RiskAssessment` | `risk_fraud` | FK `customer`, `overall_risk_score`, `risk_tier`, `segment_label`, `findings` |
| `ComplianceReport` | `risk_fraud` | `report_number` (unique), `report_type`, `high_value_tx_count`, `flagged_tx_count`, `open_fraud_alerts` |
| `Notification` | `operations` | FK `user`, `title`, `message`, `category`, `is_read` |
| `SupportTicket` | `operations` | `ticket_number` (unique), FK `user`, `assigned_to`, `priority`, `status` |
| `TicketMessage` | `operations` | FK `ticket`, FK `sender`, `body`, `is_internal` |
| `AuditLog` | `operations` | FK `actor`, `action`, `resource_type`, `resource_id`, `ip_address`, `metadata` |
