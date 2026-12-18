---
name: r-data-visualization
description: >
  Build clear, publication-ready plots with ggplot2: tidy data mapping, scales, faceting, accessible palettes (viridis/Okabe-Ito), and direct labeling. Use when creating or refining charts in R.
---

# R data visualization with ggplot2

## Purpose

Create accurate, legible, colorblind-safe ggplot2 figures with minimal visual clutter.

## When to use

- Building exploratory or publication plots with `ggplot2`.

## Core principles

1. **Map data variables inside `aes()`** and fixed styling outside `aes()`.
2. **Use colorblind-safe palettes** (`scale_color_viridis_d()`, `Okabe-Ito`).
3. **Label axes with units** and include informative titles/captions.

## Workflow

1. Save figures deterministically with `ggsave(path, width = ..., height = ..., dpi = 300)`.

## Snippets

```r
ggplot2::ggplot(df, ggplot2::aes(x = date, y = revenue, color = region)) +
  ggplot2::geom_line(linewidth = 0.8) +
  ggplot2::scale_color_viridis_d() +
  ggplot2::theme_minimal()
```

## Checklist

- [ ] Axes and legends have human-readable labels and units.
- [ ] Colorblind-safe palette used.

## Common pitfalls

- **Truncating bar-chart y-axes** away from zero.
