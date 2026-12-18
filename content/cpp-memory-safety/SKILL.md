---
name: cpp-memory-safety
description: >
  Prevent and diagnose memory corruption and undefined behavior in C and C++: bounds checking, lifetime rules, AddressSanitizer (ASan), UndefinedBehaviorSanitizer (UBSan), ThreadSanitizer (TSan), and Valgrind. Use when debugging segfaults, leaks, use-after-free, or hardening C/C++ code.
---

# C and C++ memory safety

## Purpose

Eliminate undefined behavior, out-of-bounds access, and use-after-free before code ships using bounds-safe types and sanitizers.

## When to use

- Investigating crashes, segfaults, memory leaks, or sanitizer reports.
- Reviewing pointer arithmetic, C-string handling, or buffer lifetimes.
- Adding sanitizer CI jobs (`-fsanitize=address,undefined`).

## Core principles

1. **Never ignore compiler warnings.** Treat `-Wreturn-local-addr`, `-Wdangling-gsl`, and `-Wuninitialized` as errors.
2. **Test every PR under ASan + UBSan.** `-fsanitize=address,undefined -fno-omit-frame-pointer` catches most memory and UB bugs.
3. **Replace `strcpy`/`sprintf` with bounded operations** (`std::string`, `std::format`, `snprintf`).
4. **Watch iterator and reference invalidation.** `std::vector::push_back` invalidates all iterators and references on reallocation.

## Workflow

1. Reproduce bugs with `-O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer`.
2. Run concurrency tests under `-fsanitize=thread` (cannot be combined with ASan).
3. Replace raw buffers with `std::vector`, `std::array`, or `std::span` with `.at()` or explicit size checks.

## Snippets

```cmake
if(ENABLE_SANITIZERS)
  add_compile_options(-fsanitize=address,undefined -fno-omit-frame-pointer -g)
  add_link_options(-fsanitize=address,undefined)
endif()
```

## Checklist

- [ ] ASan + UBSan build passes all tests with zero findings.
- [ ] No signed integer overflow or unaligned pointer casts.
- [ ] All C-interop buffers carry explicit lengths.

## Common pitfalls

- **Comparing iterators from different containers** or dereferencing `end()`.
- **Holding a reference into `std::vector` across `push_back`/`resize`**.
