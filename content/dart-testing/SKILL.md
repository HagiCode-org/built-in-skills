---
name: dart-testing
description: >
  Test Dart and Flutter with package:test, flutter_test, mocktail, and golden tests: widget pumping, async assertions, and fake clocks. Use when writing or fixing Dart/Flutter tests.
---

# Dart and Flutter testing

## Purpose

Write fast, deterministic unit and widget tests without flaky timers or real network calls.

## When to use

- Writing `test(...)` or `testWidgets(...)` tests.

## Core principles

1. **Use `pumpAndSettle` carefully;** prefer `pump(duration)` for infinite animations (spinners).
2. **Keep domain logic in pure Dart classes** so it runs under `dart test` in milliseconds.

## Workflow

1. Run `dart test` or `flutter test`.

## Snippets

```dart
testWidgets('increments counter on tap', (tester) async {
  await tester.pumpWidget(const MaterialApp(home: CounterPage()));
  await tester.tap(find.byIcon(Icons.add));
  await tester.pump();
  expect(find.text('1'), findsOneWidget);
});
```

## Checklist

- [ ] Widget tests wrap under `MaterialApp` / `Directionality` as needed.
- [ ] No infinite-animation `pumpAndSettle()` hangs.

## Common pitfalls

- **`pumpAndSettle()` on a `CircularProgressIndicator`**: times out.
