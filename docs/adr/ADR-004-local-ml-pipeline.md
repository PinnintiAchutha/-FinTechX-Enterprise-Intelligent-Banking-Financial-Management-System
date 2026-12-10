# ADR-004: Local Scikit-Learn ML Pipeline Without External APIs

## Status
Accepted

## Context
FinTechX requires fraud detection, credit scoring, loan eligibility, anomaly detection, customer segmentation, and spending analysis while adhering strictly to a zero external paid-API constraint and offline reproducibility.

## Decision
1. All models are trained locally using deterministic synthetic datasets seeded in `backend/apps/ml_engine/`.
2. Trained artifacts are serialized via `joblib` under `backend/ml_models/` (`*.joblib`).
3. Inference services wrap model loading lazily in memory with defensive schema alignment and feature-contribution explainers (`explainability.py`, `drift_monitor.py`).
4. Model outputs inform risk flags and advisory analytics rather than silently mutating ledger balances.

## Consequences
- Zero vendor lock-in, zero per-request API latency or cost, and repeatable CI verification.
- Requires periodic drift checks against feature distributions using `drift_monitor.py`.
