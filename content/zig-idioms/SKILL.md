---
name: zig-idioms
description: >
  Write idiomatic Zig: explicit error unions, optionals, slices, comptime generics, tagged unions, defer/errdefer, and zero hidden control flow. Use when writing or reviewing Zig code.
---

# Zig idioms

## Purpose

Write explicit, readable Zig with zero hidden allocations or hidden control flow.

## When to use

- Writing or reviewing Zig modules, data structures, or `comptime` utilities.

## Core principles

1. **No hidden allocations, no hidden control flow.** Pass `std.mem.Allocator` explicitly.
2. **Use `errdefer` for cleanup on error paths** right after acquiring a resource.
3. **Use tagged unions (`union(enum)`)** and exhaustive `switch` instead of `void*` or casts.
4. **Prefer slices (`[]const T`)** over sentinel/raw pointers.

## Workflow

1. Check `zig version` (0.13 / 0.14+).
2. Run `zig fmt --check .` and `zig build test`.

## Snippets

```zig
const Buffer = struct {
    data: []u8,
    allocator: std.mem.Allocator,

    pub fn init(allocator: std.mem.Allocator, len: usize) !Buffer {
        const data = try allocator.alloc(u8, len);
        errdefer allocator.free(data);
        return .{ .data = data, .allocator = allocator };
    }

    pub fn deinit(self: *Buffer) void {
        self.allocator.free(self.data);
    }
};
```

## Checklist

- [ ] Every allocation has a matching `deinit` / `defer` / `errdefer`.
- [ ] `zig fmt --check` passes.

## Common pitfalls

- **Returning a slice to stack-allocated memory**.
