---
name: scala-idioms
description: >
  Write idiomatic Scala 3 (and 2.13): enums, case classes, given/using, extension methods, opaque types, Option/Either, and exhaustive pattern matching. Use when writing or reviewing Scala code.
---

# Scala idioms

## Purpose

Use Scala's expressive type system cleanly while avoiding over-abstracted type-level gymnastics.

## When to use

- Writing or reviewing Scala 3 / 2.13 domain models and services.

## Core principles

1. **Prefer `enum` and `sealed trait` + `case class`** for ADTs.
2. **Use `Option`, `Either`, or typed errors** instead of `null` or throwing exceptions for expected failures.
3. **Use `opaque type` (Scala 3)** for zero-overhead domain wrappers.
4. **Keep implicits/`given`s predictable and scoped.**

## Workflow

1. Check `build.sbt` for `scalaVersion` (3.x vs 2.13.x).
2. Compile with `-Wall` / `-Xfatal-warnings` where enabled.

## Snippets

```scala
opaque type OrderId = String
object OrderId:
  def apply(raw: String): Either[String, OrderId] =
    if raw.nonEmpty then Right(raw) else Left("empty id")
```

## Checklist

- [ ] Exhaustive `match` expressions with no unchecked warnings.
- [ ] No `null` or `.get` on `Option`/`Either`.

## Common pitfalls

- **Calling `Option.get` or `Await.result`** in production code.
