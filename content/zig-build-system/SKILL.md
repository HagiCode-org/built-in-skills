---
name: zig-build-system
description: >
  Configure Zig build.zig and build.zig.zon: modules, executables, cross-compilation targets, C/C++ interop (@cImport), and test steps. Use when editing build.zig or integrating C libraries.
---

# Zig build system

## Purpose

Keep `build.zig` declarative, cross-compile cleanly, and manage dependencies via `build.zig.zon`.

## When to use

- Editing `build.zig`, `build.zig.zon`, or linking C sources.

## Core principles

1. **Expose reusable code via `b.addModule(...)`** and wire `root_module` cleanly.
2. **Respect `standardTargetOptions` and `standardOptimizeOption`** in `build.zig`.

## Workflow

1. Run `zig build` and `zig build test`.
2. Test cross-compilation with `-Dtarget=x86_64-linux-musl` or similar.

## Snippets

```zig
const target = b.standardTargetOptions(.{});
const optimize = b.standardOptimizeOption(.{});
const exe = b.addExecutable(.{
    .name = "app",
    .root_source_file = b.path("src/main.zig"),
    .target = target,
    .optimize = optimize,
});
b.installArtifact(exe);
```

## Checklist

- [ ] `zig build` and `zig build test` succeed.

## Common pitfalls

- **Hardcoding host OS paths** instead of `b.path(...)` and `b.dependency(...)`.
