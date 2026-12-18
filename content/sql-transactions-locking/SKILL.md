---
name: sql-transactions-locking
description: >
  Manage SQL transactions, isolation levels (Read Committed, Repeatable Read, Serializable), row locks, SELECT FOR UPDATE SKIP LOCKED, and deadlock avoidance. Use when designing concurrent DB updates or job queues.
---

# SQL transactions and locking

## Purpose

Keep transactions short, prevent lost updates, and avoid deadlocks under concurrent load.

## When to use

- Implementing balance transfers, inventory reservations, or DB-backed queues.

## Core principles

1. **Keep transactions short.** Never perform HTTP calls or file I/O inside an open transaction.
2. **Acquire locks in a consistent deterministic order** (e.g. sort IDs ascending before `SELECT ... FOR UPDATE`).
3. **Use `FOR UPDATE SKIP LOCKED`** for concurrent worker queues.
4. **Retry serialization/deadlock failures** (`40001` / `40P01`) at the application boundary.

## Workflow

1. Identify which invariants require row locks vs optimistic concurrency (`WHERE version = ?`).

## Snippets

```sql
BEGIN;
SELECT id, payload
FROM jobs
WHERE status = 'queued'
ORDER BY created_at
FOR UPDATE SKIP LOCKED
LIMIT 1;
-- update status = 'running' and COMMIT
```

## Checklist

- [ ] No external network calls inside DB transactions.
- [ ] Multi-row locks acquired in consistent ID order.

## Common pitfalls

- **Read-then-write without `FOR UPDATE` or optimistic version check** under Read Committed.
