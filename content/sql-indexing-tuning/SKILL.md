---
name: sql-indexing-tuning
description: >
  Design SQL indexes and tune slow queries: composite B-tree column order, partial and covering indexes, sargable predicates, and reading EXPLAIN ANALYZE. Use when optimizing slow SQL queries or designing table indexes.
---

# SQL indexing and tuning

## Purpose

Make queries index-friendly and verify execution plans with `EXPLAIN ANALYZE` rather than guessing.

## When to use

- Investigating slow queries, sequential scans, or designing indexes.

## Core principles

1. **Order composite index columns equality-first, range-last** (e.g. `(tenant_id, created_at)`).
2. **Keep predicates sargable.** Avoid wrapping indexed columns in functions (`WHERE LOWER(email) = ...` -> use functional index or citext; `WHERE created_at >= ...` instead of `DATE(created_at) = ...`).
3. **Use partial indexes (`WHERE deleted_at IS NULL`)** for skewed status/soft-delete columns.
4. **Always check `EXPLAIN (ANALYZE, BUFFERS)`** (PostgreSQL) or `EXPLAIN ANALYZE` (MySQL 8+).

## Workflow

1. Capture `EXPLAIN (ANALYZE, BUFFERS)` on realistic data volumes.
2. Identify sequential scans, high buffer reads, or inaccurate row estimates.

## Snippets

```sql
CREATE INDEX CONCURRENTLY idx_orders_tenant_open
    ON orders (tenant_id, created_at DESC)
    WHERE status = 'open';
```

## Checklist

- [ ] Predicates on indexed columns are sargable.
- [ ] Foreign keys have supporting indexes where joined or deleted.

## Common pitfalls

- **Leading wildcard `LIKE '%term%'`** on a B-tree index (use trigram `pg_trgm` or full-text search).
