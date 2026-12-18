---
name: scala-testing
description: >
  Test Scala with ScalaTest, MUnit, Weaver, and ScalaCheck: async assertions, property-based testing, and deterministic fixtures. Use when writing or fixing Scala tests.
---

# Scala testing

## Purpose

Write clean unit, async, and property-based tests in Scala.

## When to use

- Writing tests with MUnit, ScalaTest, or ScalaCheck.

## Core principles

1. **Use property-based tests (ScalaCheck)** for parsers, codecs, and algebraic invariants.
2. **Use native async test suites** (`IO`/`Future` return types) instead of `Await.result`.

## Workflow

1. Run `sbt test`.

## Snippets

```scala
class CodecSuite extends munit.FunSuite:
  test("round-trips payload"):
    val input = Payload("abc", 42)
    assertEquals(decode(encode(input)), Right(input))
```

## Checklist

- [ ] All tests pass via `sbt test`.

## Common pitfalls

- **Using `Thread.sleep` in async tests**.
