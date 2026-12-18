---
name: sql-schema-migrations
description: >
  Write safe, zero-downtime SQL schema migrations: expand-and-contract, CONCURRENTLY index creation, lock_timeout, NOT VALID constraints, and batched backfills. Use when writing DDL migrations.
---

# SQL schema migrations

## Purpose

Prevent production table locks and deployment outages during schema changes.

## When to use

- Adding/dropping columns, indexes, or constraints on live tables.

## Core principles

1. **Use expand-and-contract for breaking renames/drops:** add new column, dual-write/backfill, switch reads, then drop old column in a later deploy.
2. **Set `lock_timeout`** before `ALTER TABLE` so a blocked DDL never queues behind long queries and stalls all traffic.
3. **Create indexes `CONCURRENTLY`** (PostgreSQL) outside a transaction block.
4. **Add `CHECK` / `FOREIGN KEY` constraints as `NOT VALID`, then `VALIDATE CONSTRAINT`** in a separate step.

## Workflow

1. Review lock acquisition for every DDL statement.
2. Batch large `UPDATE` backfills (e.g. 5,000 rows per transaction).

## Snippets

```sql
SET lock_timeout = '2s';
ALTER TABLE users ADD COLUMN status text;
ALTER TABLE users ADD CONSTRAINT chk_users_status
    CHECK (status IN ('active', 'disabled')) NOT VALID;
ALTER TABLE users VALIDATE CONSTRAINT chk_users_status;
```

## Checklist

- [ ] `lock_timeout` set on `ALTER TABLE` migrations.
- [ ] No full-table rewrite on large live tables.

## Common pitfalls

- **`CREATE INDEX` without `CONCURRENTLY`** on a busy PostgreSQL table: blocks writes.
