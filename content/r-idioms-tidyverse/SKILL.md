---
name: r-idioms-tidyverse
description: >
  Write clean, fast R: vectorization, base pipe (|>), explicit pkg::fn namespaces, tidyverse/data.table idioms, and avoiding growing vectors in loops. Use when writing or reviewing R scripts and analyses.
---

# R idioms and tidyverse

## Purpose

Write reproducible, vectorized R code that avoids silent partial matching and O(n^2) loop allocations.

## When to use

- Writing `.R`, `.Rmd`, or `.qmd` (Quarto) scripts and data pipelines.

## Core principles

1. **Vectorize operations** instead of element-by-element `for` loops; pre-allocate (`vector("list", n)`) when a loop is needed.
2. **Use `<-` for assignment, `TRUE`/`FALSE` (never `T`/`F`), and `[[` for single list/column extraction.**
3. **Avoid `attach()` and `setwd()`.** Use `here::here()` or project-relative paths.
4. **Check `drop = FALSE`** when subsetting matrices/data.frames that might collapse to a vector.

## Workflow

1. Run `styler::style_file(...)` and `lintr::lint(...)` if configured.

## Snippets

```r
summary_tbl <- orders |>
  dplyr::filter(!is.na(amount)) |>
  dplyr::summarise(
    n = dplyr::n(),
    total = sum(amount),
    .by = customer_id
  )
```

## Checklist

- [ ] No `T`/`F` shorthand, `attach()`, or hardcoded `setwd()`.
- [ ] Vectorized or pre-allocated loops.

## Common pitfalls

- **`1:length(x)` when `length(x) == 0`**: produces `c(1, 0)`; use `seq_along(x)`.
