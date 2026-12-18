---
name: cpp-testing
description: >
  Test C and C++ code with GoogleTest, Catch2, CTest, and libFuzzer: fixtures, parameterized tests, sanitizer integration, and hermetic test targets. Use when adding C++ unit tests or configuring CTest.
---

# C++ testing

## Purpose

Build fast, isolated C++ unit and fuzz tests wired into CTest and runnable under sanitizers.

## When to use

- Writing unit tests with GoogleTest (`TEST`, `TEST_F`, `TEST_P`) or Catch2 (`TEST_CASE`).
- Registering tests in `CMakeLists.txt` with `enable_testing()` and `gtest_discover_tests`.
- Fuzzing parsers or binary decoders with libFuzzer.

## Core principles

1. **Keep test binaries fast and hermetic.** Do not depend on network or installed system paths.
2. **Use `gtest_discover_tests` / `catch_discover_tests`** so `ctest --output-on-failure` reports individual cases.
3. **Run tests under ASan + UBSan** in CI.
4. **Fuzz untrusted input parsers** with `LLVMFuzzerTestOneInput`.

## Workflow

1. Separate library code from `main()` so tests link the library target directly.
2. Add `tests/` target guarded by `BUILD_TESTING`.
3. Run `ctest --test-dir build --output-on-failure`.

## Snippets

```cpp
#include <gtest/gtest.h>

TEST(ParserTest, RejectsEmptyInput) {
    EXPECT_FALSE(parse_header("").has_value());
}
```

## Checklist

- [ ] Tests run cleanly with `ctest --output-on-failure`.
- [ ] No global state leaks between test cases.
- [ ] Sanitizer build passes all tests.

## Common pitfalls

- **Putting `main()` inside the library target**, causing duplicate symbol linker errors in tests.
