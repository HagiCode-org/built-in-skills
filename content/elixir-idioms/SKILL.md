---
name: elixir-idioms
description: >
  Write idiomatic Elixir: pattern matching in function heads, pipelines (|>), with expressions, structs/protocols, immutability, and mix format/credo. Use when writing or reviewing Elixir code.
---

# Elixir idioms

## Purpose

Write clear, functional Elixir that uses pattern matching and `{:ok, val} | {:error, reason}` tuples instead of defensive branching.

## When to use

- Writing or reviewing Elixir modules, contexts, or scripts.

## Core principles

1. **Pattern match in function heads** instead of deep `if`/`case` nesting.
2. **Use `{:ok, result}` / `{:error, reason}` tuples** and `with` chains for happy-path composition.
3. **Let it crash** for unexpected invariants; handle expected domain errors explicitly.
4. **Do not create atoms dynamically** from untrusted input (`String.to_existing_atom/1` only).

## Workflow

1. Run `mix format --check-formatted`.
2. Run `mix credo --strict` and `mix dialyzer` if configured.

## Snippets

```elixir
def create_order(params) do
  with {:ok, attrs} <- validate(params),
       {:ok, order} <- Repo.insert(Order.changeset(%Order{}, attrs)) do
    {:ok, order}
  end
end
```

## Checklist

- [ ] `mix format --check-formatted` passes.
- [ ] No `String.to_atom/1` on external input.

## Common pitfalls

- **Starting a pipeline `|>` with a function call** instead of a raw value.
