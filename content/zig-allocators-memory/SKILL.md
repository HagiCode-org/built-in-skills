---
name: zig-allocators-memory
description: >
  Choose and compose Zig allocators: GeneralPurposeAllocator, ArenaAllocator, FixedBufferAllocator, std.testing.allocator, and leak/double-free detection. Use when designing memory ownership in Zig.
---

# Zig allocators and memory

## Purpose

Match allocator strategy to lifetime so Zig programs are leak-free and fast.

## When to use

- Selecting allocators for parsers, request handlers, or libraries in Zig.

## Core principles

1. **Libraries accept `std.mem.Allocator`, never pick a global allocator.**
2. **Use `ArenaAllocator` for phase/request-scoped allocations** freed all at once.
3. **Use `std.testing.allocator` in all unit tests** to catch leaks automatically.

## Workflow

1. Use `GeneralPurposeAllocator` (or `DebugAllocator`) in debug builds.
2. Run `zig build test` and verify zero leaked bytes.

## Snippets

```zig
var arena = std.heap.ArenaAllocator.init(parent_allocator);
defer arena.deinit();
const alloc = arena.allocator();
```

## Checklist

- [ ] Tests use `std.testing.allocator`.
- [ ] Arena lifetime matches the phase it serves.

## Common pitfalls

- **Freeing individual items from an `ArenaAllocator` expecting memory reuse**.
