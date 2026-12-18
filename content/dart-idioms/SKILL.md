---
name: dart-idioms
description: >
  Write idiomatic Dart 3: sound null safety, sealed classes, pattern matching, records, extension types, const constructors, and dart analyze. Use when writing or reviewing Dart or Flutter code.
---

# Dart idioms

## Purpose

Use Dart 3's sound null safety, algebraic types, and `const` semantics for clean, fast code.

## When to use

- Writing or reviewing Dart 3 / Flutter code.
- Modeling states, DTOs, or utility extensions.

## Core principles

1. **Avoid `!` null-assertion operators.** Use `if (x != null)` promotion, `??`, or pattern matching.
2. **Model closed variants with `sealed class`** and exhaustive `switch` expressions.
3. **Use `final` for locals and fields** that are not reassigned; prefer `const` constructors where possible.
4. **Use `extension type`** for zero-cost wrappers around IDs or units.

## Workflow

1. Check `pubspec.yaml` for SDK constraint (`sdk: ^3.x.0`).
2. Run `dart format --output=none --set-exit-if-changed .` and `dart analyze`.

## Snippets

```dart
sealed class AuthState {}
final class SignedOut extends AuthState {}
final class SignedIn extends AuthState {
  SignedIn(this.userId);
  final String userId;
}

String label(AuthState state) => switch (state) {
  SignedOut() => 'Guest',
  SignedIn(:final userId) => 'User $userId',
};
```

## Checklist

- [ ] `dart analyze` reports zero errors and zero warnings.
- [ ] No unnecessary `!` or `dynamic` types.

## Common pitfalls

- **Using `dynamic` instead of `Object?` or generics**, bypassing static checks.
