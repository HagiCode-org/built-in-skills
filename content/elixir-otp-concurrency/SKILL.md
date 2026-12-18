---
name: elixir-otp-concurrency
description: >
  Design fault-tolerant BEAM systems with OTP: GenServer, Supervisor, DynamicSupervisor, Task.Supervisor, Registry, and avoiding single-process bottlenecks. Use when building stateful processes or supervision trees in Elixir.
---

# Elixir OTP concurrency

## Purpose

Use OTP processes only for state, isolation, or concurrency—never as artificial OOP objects.

## When to use

- Adding `GenServer`, `Supervisor`, `Task.Supervisor`, or `Registry`.

## Core principles

1. **Use modules and functions for code organization; use processes only for state, lifecycle, or concurrency.**
2. **Never block a `GenServer` with slow external calls** inside `handle_call` if callers contend on it.
3. **Always supervise tasks** with `Task.Supervisor` rather than bare `Task.async` when failure shouldn't crash the caller.

## Workflow

1. Place workers under a `Supervisor` or `DynamicSupervisor` in `Application.start/2`.
2. Use `handle_continue/2` for post-init work so `init/1` returns fast.

## Snippets

```elixir
def init(opts) do
  {:ok, %{opts: opts}, {:continue, :warm_cache}}
end
```

## Checklist

- [ ] All long-lived processes are under a `Supervisor`.
- [ ] Process mailboxes cannot grow unbounded under backpressure.

## Common pitfalls

- **Wrapping pure stateless logic in a `GenServer`**, creating a serialization bottleneck.
