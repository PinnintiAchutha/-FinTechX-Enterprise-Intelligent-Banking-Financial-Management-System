# FinTechX API Error & Validation Catalog

This catalog documents standard HTTP error payloads, redaction guarantees, and client-side extraction rules used across FinTechX REST endpoints.

## Standard Error Envelope
Error responses generated via `apps/common/error_views.py` and DRF exception handlers return structured JSON avoiding stack-trace leakage:
- `detail`: Human-safe summary message.
- `code`: Machine-readable error code where applicable (e.g., validation, throttling, step-up required, idempotency conflict).
- `errors`: Optional field-level validation map.

## Security Redaction
Sensitive headers (`Authorization`, `Cookie`) and PII fields (PINs, CVV, secrets, OTPs) are masked before diagnostic logging via `apps/common/redaction.py`.

## Frontend Handling
React services extract user-safe error messages consistently from Axios/fetch responses (tested in `frontend/src/tests/pr095_api_error_extractor.test.ts`) without exposing raw HTML error pages.
