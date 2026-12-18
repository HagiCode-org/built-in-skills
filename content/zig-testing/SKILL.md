---
name: zig-testing
description: >
  Write Zig unit tests using test blocks, std.testing.expectEqual/expectError, std.testing.allocator leak checks, and fuzzing. Use when writing or running Zig tests.
---

# Zig testing

## Purpose

Verify Zig logic and memory safety with built-in `test` blocks and leak detection.

## When to use

- Adding `test "..."` blocks or debugging test failures in Zig.

## Core principles

1. **Always pass `std.testing.allocator`** to functions under test.
2. **Test error paths explicitly** with `std.testing.expectError`.

## Workflow

1. Run `zig build test --summary all`.

## Snippets

```zig
test "rejects empty input" {
    try std.testing.expectError(error.EmptyInput, parse(""));
}
```

## Checklist

- [ ] All `test` blocks pass with zero memory leaks.

## Common pitfalls

- **Leaving `test` blocks in files not reachable from the root test file**.
