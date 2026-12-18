---
name: swift-concurrency
description: >
  Write data-race-free Swift 6 concurrency: async/await, actors, @MainActor, Sendable conformance, TaskGroup, and structured cancellation. Use when writing async Swift or fixing Swift 6 concurrency warnings.
---

# Swift concurrency

## Purpose

Satisfy Swift 6 strict concurrency checking cleanly with actors, `Sendable` types, and structured tasks.

## When to use

- Migrating completion handlers to `async`/`await` or fixing Swift 6 `Sendable` errors.
- Using `actor`, `@MainActor`, or `withTaskGroup`.

## Core principles

1. **Prefer structured concurrency (`async let`, `withTaskGroup`)** over detached `Task.detached`.
2. **Isolate UI state on `@MainActor`.**
3. **Make value types `Sendable`** and protect shared mutable state with `actor`.
4. **Beware actor reentrancy:** re-check invariants after every `await` inside an `actor`.

## Workflow

1. Enable strict concurrency checking in `Package.swift` / Xcode build settings.
2. Check `Task.checkCancellation()` in long loops.
3. Avoid `nonisolated(unsafe)` except as a documented last resort.

## Snippets

```swift
actor TokenCache {
    private var cached: String?
    func token(loader: @Sendable () async throws -> String) async throws -> String {
        if let cached { return cached }
        let fresh = try await loader()
        cached = fresh
        return fresh
    }
}
```

## Checklist

- [ ] UI updates happen on `@MainActor`.
- [ ] Long-running tasks check `Task.isCancelled` / `Task.checkCancellation()`.
- [ ] No unguarded `@unchecked Sendable`.

## Common pitfalls

- **Assuming actor state cannot change across an `await`** (actor reentrancy).
