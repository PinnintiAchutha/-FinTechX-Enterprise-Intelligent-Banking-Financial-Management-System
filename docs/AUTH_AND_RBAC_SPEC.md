# Authentication & RBAC Specification – FinTechX

## 1. JWT Token Lifecycle
- Access tokens expire in `60` minutes; rotating refresh tokens expire in `7` days and blacklist previous tokens.
- Claims include `user_id`, `role`, `email`, `jti`, and `exp`.

## 2. Account Lockout & Recovery
- 5 consecutive failed logins trigger a 15-minute lockout (`locked_until`).
- Successful authentication after lockout expiration clears counters automatically.
- Signed `TimestampSigner` tokens enable secure password reset and email verification flows without storing plaintext secrets.

## 3. Role Capability Matrix
| Role | Rank | Core Capabilities |
|------|------|-------------------|
| `CUSTOMER` | 10 | Own accounts, transfers, loans, cards, budgets, support |
| `EMPLOYEE` | 20 | KYC review, loan underwriting decisions, account freeze, support resolution |
| `RISK_ANALYST` | 30 | Fraud alert investigation, risk assessments, compliance reporting |
| `BRANCH_MANAGER` | 40 | Branch CRUD, staff onboarding, employee oversight |
| `ADMIN` | 100 | Full platform control, role assignment, user unlock/deactivation |
