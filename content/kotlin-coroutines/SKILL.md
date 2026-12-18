---
name: kotlin-coroutines
description: >
  Write structured concurrent Kotlin with coroutines and Flow: CoroutineScope, Dispatchers, cancellation, exception handling, StateFlow/SharedFlow, and avoiding GlobalScope. Use when writing async Kotlin, Android, or Ktor/Spring code.
---

# Kotlin coroutines

## Purpose

Keep asynchronous Kotlin structured so coroutines never leak, respect cancellation, and run on the right dispatcher.

## When to use

- Writing `suspend` functions, `Flow` pipelines, or parallel `async` calls.
- Debugging coroutine leaks, swallowed `CancellationException`, or main-thread blocking.

## Core principles

1. **Never use `GlobalScope`.** Tie every coroutine to a structured `CoroutineScope` (`coroutineScope`, `viewModelScope`, `lifecycleScope`).
2. **Never swallow `CancellationException`.** If catching `Exception`/`Throwable`, rethrow `CancellationException`.
3. **Inject `Dispatchers` rather than hardcoding `Dispatchers.IO`.** Makes testing deterministic.
4. **Make `suspend` functions main-safe.** Switch to `Dispatchers.IO` or `Dispatchers.Default` inside the function that needs it.

## Workflow

1. Wrap parallel decompositions in `coroutineScope { async { ... } }` so failures cancel siblings.
2. Use `Flow` for cold streams and `StateFlow` for observable state.
3. Test with `runTest` from `kotlinx-coroutines-test`.

## Snippets

```kotlin
suspend fun loadDashboard(userId: String): Dashboard = coroutineScope {
    val profile = async { repo.fetchProfile(userId) }
    val alerts = async { repo.fetchAlerts(userId) }
    Dashboard(profile.await(), alerts.await())
}
```

## Checklist

- [ ] No `GlobalScope.launch` or `runBlocking` inside `suspend` functions.
- [ ] `CancellationException` is never caught and swallowed.
- [ ] Dispatchers are injectable for tests.

## Common pitfalls

- **Calling `runBlocking` on the main/UI or Netty event-loop thread**: deadlocks.
- **Catching `Throwable` in `catch` blocks** and accidentally swallowing `CancellationException`.
