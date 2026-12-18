---
name: dart-async-isolates
description: >
  Handle async and CPU-bound work in Dart: Future, Stream, unawaited, StreamSubscription cancellation, and Isolate.run. Use when writing async Dart/Flutter code or avoiding UI jank.
---

# Dart async and isolates

## Purpose

Keep the Dart event loop responsive, cancel stream subscriptions, and offload heavy work with `Isolate.run`.

## When to use

- Working with `Future`, `Stream`, or heavy JSON/crypto parsing in Dart/Flutter.

## Core principles

1. **Always `await` or explicitly mark `unawaited(...)`** for intentional fire-and-forget futures.
2. **Cancel every `StreamSubscription`** in `dispose()` or `close()`.
3. **Offload heavy CPU work (JSON decoding, hashing, image processing) with `Isolate.run(() => ...)`** so Flutter frames stay under 16ms.

## Workflow

1. Enable `unawaited_futures` and `cancel_subscriptions` in `analysis_options.yaml`.
2. Check `mounted` before using `BuildContext` after an `await`.

## Snippets

```dart
Future<ParsedBundle> parseLargePayload(String raw) {
  return Isolate.run(() => ParsedBundle.fromJson(jsonDecode(raw) as Map<String, Object?>));
}
```

## Checklist

- [ ] Every `StreamSubscription` is cancelled on teardown.
- [ ] No synchronous heavy work on the UI isolate.

## Common pitfalls

- **Forgetting `if (!context.mounted) return;` after `await`** in Flutter `State`.
