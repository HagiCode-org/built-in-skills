---
name: kotlin-testing
description: >
  Test Kotlin with JUnit 5, kotlin.test, MockK, Turbine for Flow, and kotlinx-coroutines-test (runTest). Use when writing or fixing Kotlin unit and coroutine tests.
---

# Kotlin testing

## Purpose

Write fast, deterministic Kotlin tests including virtual-time coroutine and Flow assertions.

## When to use

- Testing `suspend` functions or `Flow` emissions.
- Using MockK (`every`, `coEvery`, `verify`) or `kotlin.test`.

## Core principles

1. **Use `runTest` for coroutine tests.** It advances virtual time automatically so `delay()` takes 0ms.
2. **Use Turbine (`flow.test { ... }`)** to assert `Flow` emissions and completion cleanly.
3. **Prefer fakes over heavy mocking** for repositories and clocks.

## Workflow

1. Pass `StandardTestDispatcher` into classes that accept a `CoroutineDispatcher`.
2. Use `coEvery` / `coVerify` only for `suspend` mocks.
3. Run `./gradlew test`.

## Snippets

```kotlin
@Test
fun emitsUpdatedCount() = runTest {
    val counter = CounterFlow()
    counter.counts.test {
        assertEquals(0, awaitItem())
        counter.increment()
        assertEquals(1, awaitItem())
        cancelAndIgnoreRemainingEvents()
    }
}
```

## Checklist

- [ ] Coroutine tests use `runTest`, not `runBlocking` with `Thread.sleep`.
- [ ] `Flow` tests cancel or consume remaining events cleanly.

## Common pitfalls

- **Mixing `UnconfinedTestDispatcher` and `StandardTestDispatcher`** without understanding eager vs queued execution.
