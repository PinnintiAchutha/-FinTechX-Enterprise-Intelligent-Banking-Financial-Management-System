# Runbook: High-Risk Fraud Alert Incident Response

## Trigger
A `FraudAlert` record (`apps/risk_fraud/models.py`) is raised with high risk score or velocity/unusual-transaction flags.

## Immediate Triage
1. Inspect the alert payload, linked transaction reference, and local ML feature explanation (`apps/ml_engine/anomaly_explainer.py`).
2. Review customer recent transfers, card activity, and active sessions (`session_security.py`).
3. Temporarily freeze affected cards (`apps/cards/security.py`) or pause scheduled transfers if account takeover is suspected.

## Resolution & Audit
1. Record analyst findings and update `FraudAlert` status transitions cleanly.
2. Check compliance reporting export readiness (`apps/risk_fraud/exporters.py`).
3. Verify SLA adherence via `apps/operations/sla.py` and close customer notification tickets once resolved.
