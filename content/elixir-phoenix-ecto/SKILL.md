---
name: elixir-phoenix-ecto
description: >
  Build Phoenix and Ecto applications: bounded contexts, Ecto.Changeset, Ecto.Multi transactions, N+1 preloading, and LiveView lifecycle. Use when working on Phoenix controllers, LiveView, or Ecto schemas.
---

# Elixir Phoenix and Ecto

## Purpose

Keep Phoenix contexts cohesive, Ecto queries N+1-free, and transactions atomic with `Ecto.Multi`.

## When to use

- Writing Phoenix contexts, LiveViews, Ecto schemas, or migrations.

## Core principles

1. **Keep business rules in Phoenix Contexts**, not controllers or LiveViews.
2. **Use `Ecto.Multi`** for multi-step database transactions.
3. **Preload associations explicitly** (`Repo.preload` or `join` + `preload`) to prevent N+1 queries.

## Workflow

1. Run `mix ecto.migrate` and `mix test`.

## Snippets

```elixir
Ecto.Multi.new()
|> Ecto.Multi.insert(:order, Order.changeset(%Order{}, attrs))
|> Ecto.Multi.update_all(:decrement, stock_query, inc: [qty: -1])
|> Repo.transaction()
```

## Checklist

- [ ] Changesets cast and validate only permitted fields.
- [ ] No N+1 queries in LiveView/controller renders.

## Common pitfalls

- **Doing heavy DB work twice in LiveView `mount/3`** (unconnected + connected) without checking `connected?(socket)`.
