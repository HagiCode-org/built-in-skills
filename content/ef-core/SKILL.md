---
name: ef-core
description: >
  Entity Framework Core data access: DbContext lifetime, tracking versus no-tracking, N+1 and Include,
  migrations, concurrency tokens, transactions, bulk updates and query checks. Use when writing or
  reviewing EF Core code or migrations, or when the user mentions AsNoTracking, N+1, migrations,
  DbUpdateConcurrencyException, ExecuteUpdate or slow queries.
---

# Entity Framework Core

## Purpose

Use EF Core for correct and efficient data access: know what each query sends to the database, what it tracks, and how schema changes are applied. Most EF Core problems come from implicit behaviour that is invisible in the C# code.

## When to use

- Writing a repository, query or command handler that uses `DbContext`.
- Adding or reviewing a migration.
- Investigating a slow endpoint or a database call count that is too high.
- Handling concurrent updates or multi-step writes.

## Core principles

1. **Look at the SQL.** Use `ToQueryString()` or the database logs for any query you did not write by hand.
2. **Track only what you will change.** Tracking costs memory and identity resolution.
3. **Shape the query, not the list.** Project to the columns you need; load related data deliberately.
4. **Migrations are reviewed artifacts.** Generate them, read them, and never edit one that has been applied.
5. **Match the EF Core version and tool version.** The `dotnet-ef` tool and the `Microsoft.EntityFrameworkCore` packages should be the same major version.

## DbContext lifetime

- The default registration (`AddDbContext`) is scoped: one context per request or unit of work.
- A `DbContext` is not thread-safe. Never share one across concurrent tasks, and never store one in a singleton.
- For background jobs or parallel work, inject `IDbContextFactory<TContext>` and create a context per unit of work.

## Tracking and queries

```csharp
// Read-only list: no tracking, projection to what the caller needs.
var rows = await db.Orders
    .AsNoTracking()
    .Where(o => o.CustomerId == customerId)
    .OrderByDescending(o => o.CreatedAt)
    .Take(50)
    .Select(o => new OrderListItem(o.Id, o.Total, o.CreatedAt))
    .ToListAsync(ct);

// Write path: tracked, changed, saved once.
var order = await db.Orders.FirstAsync(o => o.Id == id, ct);
order.Ship(DateTimeOffset.UtcNow);
await db.SaveChangesAsync(ct);
```

## N+1 and related data

- Accessing a navigation property inside a loop issues one query per row. Load it with `Include` or, better, project in one query.
- Multiple collection `Include`s produce cartesian explosions. Use `AsSplitQuery()` when you must load several collections, and check the result is consistent with your isolation needs.
- Lazy loading proxies hide queries. Prefer explicit loading in services that run in hot paths.

## Migrations

```bash
dotnet ef migrations add AddOrderShippedAt --project src/Data --startup-project src/Api
dotnet ef migrations script --idempotent --output artifacts/migrate.sql --project src/Data --startup-project src/Api
dotnet ef database update --project src/Data --startup-project src/Api
```

1. Change the model, then add the migration with a descriptive name.
2. Open the generated `Up` and `Down` methods and the SQL script. Check for data loss (dropped columns, type narrowing).
3. Apply scripts through the deployment pipeline for shared environments; use `database update` only for local work.
4. Commit the migration and the model snapshot together.

## Concurrency

- Add a row version (`IsRowVersion()` on SQL Server, or a `[Timestamp]` attribute) or mark a property with `IsConcurrencyToken()`.
- Catch `DbUpdateConcurrencyException`, reload the entries, and decide whether to merge, retry or report a conflict.

## Transactions and bulk changes

- `SaveChangesAsync` wraps one call in a transaction. For several calls, use `db.Database.BeginTransactionAsync(ct)` and commit explicitly.
- For set-based changes that should not load entities, use `ExecuteUpdateAsync` and `ExecuteDeleteAsync`. They bypass change tracking and the model's change detection, so enforce invariants in the SQL or in code paths that call them.

## Performance checks

- Index columns used in `Where`, `OrderBy` and join keys; declare them with `HasIndex`.
- Always order before `Skip` and `Take` so pagination is stable.
- Avoid `Count()` on large tables for paging UIs when an approximate or keyset approach is enough.
- Keyset pagination (`Where(o => o.Id > lastId)`) scales better than deep `Skip`.
- Count queries in a test: assert the number of round trips for a hot path.

## Checklist

- [ ] Read-only queries use `AsNoTracking` or a projection.
- [ ] No navigation access inside loops without a prior load.
- [ ] Every migration was read, including its `Down`.
- [ ] Concurrent writes have a concurrency token and a conflict path.
- [ ] No `DbContext` is shared across threads or stored in a singleton.

## Common pitfalls

- Calling `ToList()` early and then filtering in memory: the filter is no longer in SQL.
- Client-side evaluation of expressions the provider cannot translate: check the query log for unexpected full scans.
- Editing an applied migration instead of adding a new one: environments diverge.
- Ignoring `SaveChanges` return values or swallowing `DbUpdateException`.
- Using `ExecuteUpdate` on an entity whose other properties must change in sync, then assuming tracked state is current.
- Seeding data with `HasData` that changes between releases: each change becomes a migration with data updates.
