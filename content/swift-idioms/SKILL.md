---
name: swift-idioms
description: >
  Write idiomatic Swift: value types (struct/enum), protocol-oriented design, safe optional unwrapping, typed throws, and Swift API Design Guidelines. Use when writing or reviewing Swift code for clarity and safety.
---

# Swift idioms

## Purpose

Write expressive, value-first Swift that avoids force-unwraps and unnecessary reference-type sharing.

## When to use

- Designing Swift models, protocols, or extensions.
- Reviewing Swift code for `!` force-unwraps or retain cycles.

## Core principles

1. **Prefer `struct` and `enum` over `class`** unless reference semantics or inheritance is required.
2. **Avoid force-unwrapping (`!`) and `try!`.** Use `guard let`, `if let`, or propagate errors.
3. **Use `weak self` in escaping closures** that outlive the current scope to prevent retain cycles.
4. **Follow Swift API Design Guidelines:** clear at the point of use, fluent naming.

## Workflow

1. Model states as `enum` with associated values rather than boolean flags.
2. Use `guard` for early returns to keep nesting shallow.
3. Run `swiftlint` / `swiftformat` if configured.

## Snippets

```swift
enum FetchError: Error {
    case notFound(id: String)
    case network(URLError)
}

func displayName(for user: User?) -> String {
    guard let user else { return "Guest" }
    return user.name
}
```

## Checklist

- [ ] Zero `!` force-unwraps in production code.
- [ ] Escaping closures capture `[weak self]` when referencing `self`.
- [ ] Value types conform to `Equatable`/`Hashable`/`Sendable` where appropriate.

## Common pitfalls

- **Strong reference cycles** between delegates or escaping closures and `self`.
