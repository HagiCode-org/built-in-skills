---
name: dart-flutter-patterns
description: >
  Build maintainable Flutter UIs: small StatelessWidget composition, const widgets, state management (Riverpod/Bloc/ChangeNotifier), and theme/layout hygiene. Use when building or reviewing Flutter widgets.
---

# Dart and Flutter patterns

## Purpose

Keep Flutter widget trees shallow, rebuilds localized, and business logic out of `build()`.

## When to use

- Creating or refactoring Flutter widgets, screens, or state providers.

## Core principles

1. **Extract subwidgets as `StatelessWidget` classes, not helper methods** (`Widget _buildHeader()`), so Flutter can skip unnecessary rebuilds.
2. **Never trigger async side effects or network calls inside `build()`.**
3. **Pass `const` constructors and `Key`s** in lists (`ListView.builder`).

## Workflow

1. Keep `build()` pure and fast.
2. Run `flutter analyze` and `flutter test`.

## Snippets

```dart
class UserBadge extends StatelessWidget {
  const UserBadge({super.key, required this.name});
  final String name;

  @override
  Widget build(BuildContext context) => Chip(label: Text(name));
}
```

## Checklist

- [ ] No `Widget _build...()` helper methods for complex subtrees.
- [ ] Controllers (`TextEditingController`, `AnimationController`) disposed in `dispose()`.

## Common pitfalls

- **Calling `setState` after the widget is disposed**.
