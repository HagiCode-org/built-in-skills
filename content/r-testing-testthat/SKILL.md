---
name: r-testing-testthat
description: >
  Test R code and packages with testthat (edition 3): expect_equal, expect_error, snapshot tests, withr for local state, and fixtures. Use when writing or fixing R unit tests.
---

# R testing with testthat

## Purpose

Write isolated, deterministic R tests that clean up temporary files and options automatically.

## When to use

- Writing `tests/testthat/test-*.R` files.

## Core principles

1. **Use `testthat` edition 3** (`Config/testthat/edition: 3` in `DESCRIPTION`).
2. **Use `withr::local_tempdir()` / `withr::local_options()`** so test state resets automatically.
3. **Test `NA`, `NULL`, empty data frames, and factor levels.**

## Workflow

1. Run `devtools::test()` or `testthat::test_local()`.

## Snippets

```r
testthat::test_that("handles empty input gracefully", {
  testthat::expect_equal(compute_mean(numeric(0)), NA_real_)
})
```

## Checklist

- [ ] `devtools::test()` passes without modifying global options or working directory.

## Common pitfalls

- **Using `expect_identical` on floating-point calculations** instead of `expect_equal` with tolerance.
