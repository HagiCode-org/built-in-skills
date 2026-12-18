---
name: shader-performance-profiling
description: >
  Profile and optimize GPU shaders: ALU vs bandwidth bottlenecks, register pressure, occupancy, mipmaps, and RenderDoc/Nsight/PIX inspection. Use when diagnosing GPU frame drops or slow kernels.
---

# Shader performance and profiling

## Purpose

Measure whether a pass is ALU-bound, texture-bound, or memory-bound before rewriting shader math.

## When to use

- Investigating GPU frame time spikes or low kernel occupancy.

## Core principles

1. **Profile in a real GPU capture** (RenderDoc, Nsight Graphics, PIX, or Xcode Metal Debugger) before micro-optimizing.
2. **Use mipmaps and appropriate texture formats** (BCn/ASTC) to reduce bandwidth and cache misses.
3. **Minimize live registers** in complex shaders to keep wave/warp occupancy healthy.

## Workflow

1. Capture a frame, identify the slowest draw/dispatch, and check ALU vs L2/VRAM stall counters.

## Snippets

```hlsl
// Prefer mad/fma-friendly expressions and precompute invariants on CPU
float3 lit = mad(diffuse, ndotl, ambient);
```

## Checklist

- [ ] Optimization backed by before/after GPU pass timings.
- [ ] No per-pixel loops that can be precomputed into a LUT or vertex stage.

## Common pitfalls

- **Micro-optimizing ALU** in a memory-bandwidth-bound fullscreen pass.
