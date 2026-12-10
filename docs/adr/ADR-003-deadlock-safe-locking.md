# ADR-003: Deadlock-Safe Deterministic Row Locking

## Status
Accepted

## Context
Concurrent transfers between Account A -> Account B and Account B -> Account A can deadlock if row locks are acquired in opposite order.

## Decision
`TransferService.execute_transfer` sorts participating account UUIDs lexicographically (`sorted([src_id, dst_id], key=str)`) before issuing `select_for_update()`.

## Consequences
Eliminates circular lock-wait deadlocks under concurrent transfer load.
