---
name: shader-hlsl-glsl-wgsl
description: >
  Write clean, portable fragment, vertex, and compute shaders in HLSL, GLSL, and WGSL: coordinate spaces, branchless math, precision, and sampling. Use when writing or reviewing shader code.
---

# Shader idioms (HLSL, GLSL, WGSL)

## Purpose

Write mathematically sound, divergence-free shaders with explicit coordinate spaces and gamma/linear discipline.

## When to use

- Writing `.hlsl`, `.glsl`, `.wgsl`, `.vert`, `.frag`, or `.comp` shaders.

## Core principles

1. **Document coordinate spaces** (`world`, `view`, `clip`, `tangent`, `UV`) on variables and structs.
2. **Keep color math in linear space;** convert to sRGB only at final output/swapchain.
3. **Normalize interpolated vectors** (`normalize(vNormal)`) in the fragment shader.
4. **Guard `pow(x, y)` and `acos(x)` inputs** (`max(x, 0.0)`, `clamp(x, -1.0, 1.0)`) to prevent `NaN` propagation across pixels.

## Workflow

1. Validate shaders with `glslangValidator`, `dxc`, or `naga` (WGSL).

## Snippets

```wgsl
let n = normalize(in.world_normal);
let l = normalize(light.dir);
let ndotl = max(dot(n, l), 0.0);
let color = albedo.rgb * light.color * ndotl;
```

## Checklist

- [ ] No unguarded `pow` of negative numbers or division by zero.
- [ ] Interpolated normals re-normalized in fragment stage.

## Common pitfalls

- **Calling `textureSample` / `tex2D` inside non-uniform control flow** (use `textureSampleLevel` / `SampleLevel` with explicit LOD).
