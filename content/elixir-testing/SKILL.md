---
name: elixir-testing
description: >
  Test Elixir with ExUnit, Mox, and Ecto.Adapters.SQL.Sandbox: async: true isolation, behaviour-based mocks, and deterministic tests. Use when writing or fixing ExUnit tests.
---

# Elixir testing

## Purpose

Write fast, parallel ExUnit suites with `async: true` and explicit behaviour contracts.

## When to use

- Writing `ExUnit.Case` tests or mocking external HTTP clients.

## Core principles

1. **Use `use ExUnit.Case, async: true`** whenever tests do not mutate global state.
2. **Define a `@behaviour` and use `Mox`** for external APIs instead of global patching.

## Workflow

1. Run `mix test`.

## Snippets

```elixir
defmodule MyApp.BillingTest do
  use ExUnit.Case, async: true
  test "calculates tax" do
    assert MyApp.Billing.tax(1000) == 100
  end
end
```

## Checklist

- [ ] `mix test` passes cleanly.
- [ ] No `Process.sleep` in async tests (use `assert_receive`).

## Common pitfalls

- **Using `Process.sleep`** instead of `assert_receive` or `ExUnit.CaptureLog`.
