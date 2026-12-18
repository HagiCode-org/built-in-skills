---
name: r-packages-renv
description: >
  Develop R packages and reproducible environments: DESCRIPTION, NAMESPACE, roxygen2, renv.lock, and R CMD check. Use when structuring R packages or locking dependencies.
---

# R packages and renv

## Purpose

Keep R projects reproducible across machines with `renv` and clean package metadata.

## When to use

- Editing `DESCRIPTION`, `renv.lock`, or running `devtools::check()`.

## Core principles

1. **Use `renv` (`renv.lock`)** for reproducible analysis environments.
2. **Document exported functions with `roxygen2`** and never hand-edit `NAMESPACE`.
3. **Use `pkg::fn()` inside packages** and declare dependencies in `DESCRIPTION` (`Imports` vs `Suggests`).

## Workflow

1. Run `devtools::document()` and `devtools::check()` (zero errors, warnings, or notes).

## Snippets

```r
# Regenerate documentation and run full R CMD check
devtools::document()
devtools::check()
```

## Checklist

- [ ] `R CMD check` passes with 0 errors, 0 warnings.
- [ ] `renv::status()` is clean for analysis projects.

## Common pitfalls

- **Calling `library()` inside package functions** instead of `Imports` + `::`.
