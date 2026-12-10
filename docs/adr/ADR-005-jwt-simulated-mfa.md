# ADR-005: JWT Authentication with Simulated MFA & Step-Up Guards

## Status
Accepted

## Context
Banking workflows (authentication, role-based staff operations, and high-risk transfers/profile updates) require stateless API tokens for React SPA integration alongside enforceable session revocation and step-up checks.

## Decision
1. Primary API authentication uses `djangorestframework-simplejwt` with short-lived access tokens and rotating refresh tokens.
2. Token claims carry role and session metadata validated by `token_claims.py` and `session_security.py`.
3. Privileged actions pass through simulated MFA / step-up verification (`step_up.py`, `mfa_recovery.py`) without requiring paid SMS/OTP gateways.
4. RBAC hierarchy (`role_hierarchy.py`, `scope_guards.py`) strictly separates Customer, Employee, Branch Manager, Risk Analyst, and Admin scopes.

## Consequences
- Clean decoupled React/DRF authentication with deterministic test coverage.
- Simulated OTP codes must remain disabled outside non-production/demo flows if adapted to live telecom providers later.
