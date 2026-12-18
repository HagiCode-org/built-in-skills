---
name: sql-query-patterns
description: >
  Write accurate, readable SQL across PostgreSQL, MySQL, and SQLite: CTEs, window functions, lateral joins, NULL/three-valued logic, and avoiding correlated subqueries. Use when writing or reviewing SQL queries.
---

# SQL query patterns

## Purpose

Write declarative, set-based SQL that handles `NULL`s accurately and avoids row-by-row N+1 queries.

## When to use

- Writing analytical queries, pagination, or complex joins in SQL.

## Core principles

1. **Use CTEs (`WITH`) to name logical steps** rather than nesting 4 levels of subqueries.
2. **Remember three-valued `NULL` logic:** `NOT IN (subquery)` returns zero rows if the subquery yields any `NULL`; use `NOT EXISTS` instead.
3. **Use window functions (`ROW_NUMBER()`, `SUM() OVER (...)`)** instead of self-joins for ranking and running totals.
4. **Prefer keyset/cursor pagination (`WHERE (created_at, id) < (?, ?)`)** over large `OFFSET`.

## Workflow

1. Confirm the target SQL dialect (PostgreSQL, MySQL, SQLite, SQL Server).
2. Verify `NULL` edge cases and `GROUP BY` completeness.

## Snippets

```sql
WITH ranked AS (
    SELECT
        o.id,
        o.customer_id,
        o.created_at,
        ROW_NUMBER() OVER (PARTITION BY o.customer_id ORDER BY o.created_at DESC) AS rn
    FROM orders o
)
SELECT id, customer_id, created_at
FROM ranked
WHERE rn = 1;
```

## Checklist

- [ ] Explicit column list (no `SELECT *` in production queries).
- [ ] `NOT EXISTS` used instead of `NOT IN` on nullable columns.

## Common pitfalls

- **`COUNT(col)` vs `COUNT(*)`**: `COUNT(col)` skips `NULL`s.
