---
name: sql-testing-validation
description: >
  Test SQL queries, migrations, constraints, and query plans using ephemeral databases, pgTAP, or SQLite/Testcontainers: verifying constraints, edge cases, and migration rollbacks. Use when testing SQL or migrations.
---

# SQL testing and validation

## Purpose

Verify SQL correctness, constraint enforcement, and migration idempotency against a real engine.

## When to use

- Writing tests for complex SQL queries, views, functions, or migrations.

## Core principles

1. **Test against the real target engine** (PostgreSQL via Testcontainers/pgTAP, not SQLite for Postgres queries).
2. **Test `NULL`, empty sets, duplicates, and boundary dates.**
3. **Verify migration up + down + up** on a clean database.

## Workflow

1. Seed minimal fixture rows covering edge cases.
2. Assert both result sets and constraint violations.

## Snippets

```sql
-- Verify unique constraint prevents duplicate active slugs
INSERT INTO items (id, slug, active) VALUES (1, 'alpha', true);
-- Expect unique_violation on second active insert:
-- INSERT INTO items (id, slug, active) VALUES (2, 'alpha', true);
```

## Checklist

- [ ] Migrations apply cleanly from empty schema.
- [ ] Boundary and `NULL` cases covered.

## Common pitfalls

- **Testing PostgreSQL-specific SQL against SQLite** and missing dialect/type differences.
