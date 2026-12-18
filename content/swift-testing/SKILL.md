---
name: swift-testing
description: >
  Test Swift packages and apps with Swift Testing (@Test, #expect, #require, @Suite) and XCTest: async tests, parameterized tests, and protocol-based fakes. Use when writing or debugging Swift tests.
---

# Swift testing

## Purpose

Write fast, readable Swift tests using Swift Testing macros and deterministic protocol-based doubles.

## When to use

- Writing unit tests with `import Testing` (`@Test`, `#expect`) or `XCTest`.
- Testing async/actor code in Swift.

## Core principles

1. **Prefer Swift Testing (`@Test`, `#expect`, `#require`)** for new unit tests on Swift 6+ toolchains.
2. **Use `#require`** when a nil/error should abort the current test immediately.
3. **Parameterize with `@Test(arguments: ...)`** instead of loops inside a single test.

## Workflow

1. Inject dependencies via protocols or closures.
2. Run `swift test` (or `xcodebuild test`).

## Snippets

```swift
import Testing

@Test(arguments: ["a@b.com", "user+tag@example.org"])
func acceptsValidEmails(email: String) {
    #expect(EmailValidator.isValid(email))
}
```

## Checklist

- [ ] `swift test` passes with zero warnings.
- [ ] Async tests await results directly without arbitrary `sleep`.

## Common pitfalls

- **Using `XCTestExpectation` with long timeouts** when `async` test functions work directly.
