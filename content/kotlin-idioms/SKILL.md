---
name: kotlin-idioms
description: >
  Write idiomatic Kotlin: null-safety without !!, data and sealed classes, expression bodies, scope functions, extension functions, and immutable collections. Use when writing or reviewing Kotlin code for clarity and idiomatic style.
---

# Kotlin idioms

## Purpose

Leverage Kotlin's type system and concise standard library without abusing scope functions or `!!`.

## When to use

- Writing or reviewing Kotlin classes, DTOs, or domain logic.
- Converting Java-style code into idiomatic Kotlin.

## Core principles

1. **Never use `!!` in production code.** Use `?.`, `?:`, `requireNotNull`, or smart casts.
2. **Model closed states with `sealed interface` / `sealed class` and `data class`.**
3. **Prefer `val` and read-only `List`/`Map`/`Set`.**
4. **Use scope functions (`let`, `apply`, `also`, `run`) sparingly.** If nesting more than one, use a normal variable.

## Workflow

1. Model domain data as `data class` and `value class` (inline) for type-safe IDs.
2. Validate preconditions in `init` with `require` / `check`.
3. Run `ktlint` or `detekt` if configured.

## Snippets

```kotlin
@JvmInline value class UserId(val value: String)

sealed interface LoadState<out T> {
    data object Loading : LoadState<Nothing>
    data class Ready<T>(val data: T) : LoadState<T>
    data class Failed(val message: String) : LoadState<Nothing>
}
```

## Checklist

- [ ] Zero `!!` operators in non-test code.
- [ ] Exhaustive `when` expressions on `sealed` hierarchies without `else`.
- [ ] Public APIs return read-only collection interfaces.

## Common pitfalls

- **Overusing `let` chains** where `if (x != null)` is clearer.
- **Using `data class` with mutable `var` properties** as map keys.
