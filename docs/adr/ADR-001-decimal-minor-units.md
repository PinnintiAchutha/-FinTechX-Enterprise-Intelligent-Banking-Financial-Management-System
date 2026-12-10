# ADR-001: Decimal Monetary Arithmetic and Minor Units

## Status
Accepted

## Context
Floating-point arithmetic (`float`) introduces binary rounding drift in financial ledgers and interest schedules.

## Decision
All monetary columns use `DecimalField(max_digits=14..18, decimal_places=2)` quantized via `ROUND_HALF_UP` in `apps.common.money`, supplemented by `to_minor_units` / `from_minor_units` integer cent helpers.

## Consequences
Zero binary floating-point rounding discrepancies across transfers, loans, cards, and double-entry reconciliation.
