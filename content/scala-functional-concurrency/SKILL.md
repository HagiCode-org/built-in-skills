---
name: scala-functional-concurrency
description: >
  Write safe concurrent Scala with Future, Cats Effect (IO), or ZIO: ExecutionContext discipline, resource safety (Resource/Scope), and cancellation. Use when writing async or effectful Scala code.
---

# Scala functional concurrency

## Purpose

Prevent thread-pool starvation and resource leaks in Future, Cats Effect, or ZIO applications.

## When to use

- Using `Future`, `IO`, `ZIO`, or configuring `ExecutionContext`.

## Core principles

1. **Never use `ExecutionContext.Implicits.global` for blocking I/O.** Isolate blocking work on a dedicated blocker pool.
2. **Use `Resource` (Cats Effect) or `ZIO.acquireRelease`** for files, DB pools, and clients.
3. **Avoid `Await.result` outside tests/entrypoints.**

## Workflow

1. Keep `Future` composition non-blocking; use `Future.traverse` or `parTraverse` with bounded concurrency.

## Snippets

```scala
def loadBoth(id: String)(using ExecutionContext): Future[(User, Orders)] =
  val userF = fetchUser(id)
  val ordersF = fetchOrders(id)
  for
    user <- userF
    orders <- ordersF
  yield (user, orders)
```

## Checklist

- [ ] Parallel `Future`s are started before the `for`-comprehension.
- [ ] Blocking calls run on a dedicated blocking pool.

## Common pitfalls

- **Creating `Future`s sequentially inside a `for`-comprehension** instead of starting them beforehand.
