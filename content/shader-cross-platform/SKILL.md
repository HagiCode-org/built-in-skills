---
name: shader-cross-platform
description: >
  Handle cross-API GPU differences across Vulkan, DirectX 12, Metal, OpenGL, and WebGPU: clip-space Y/Z ranges, UV origin, matrix row/column order, and binding models. Use when porting shaders across graphics APIs.
---

# Cross-platform shader conventions

## Purpose

Eliminate upside-down textures, clipped depth, and transposed matrices when targeting multiple GPU backends.

## When to use

- Porting shaders between OpenGL, Vulkan, DX12, Metal, and WebGPU.

## Core principles

1. **Account for NDC depth `[0, 1]` (DX12/Vulkan/Metal/WebGPU) vs `[-1, 1]` (OpenGL).**
2. **Account for UV `(0, 0)` top-left vs bottom-left** and Vulkan inverted clip-space Y.
3. **Respect std140 / std430 / WGSL uniform alignment rules** (16-byte `vec4` alignment in uniform buffers).

## Workflow

1. Use `naga` or `SPIRV-Cross` / `dxc` to validate cross-compiled targets.

## Snippets

```wgsl
// Pad uniform structs explicitly to 16-byte boundaries
struct Uniforms {
    mvp: mat4x4<f32>,
    tint: vec4<f32>,
}
```

## Checklist

- [ ] Uniform buffer structs match host-side padding/alignment.
- [ ] Depth range and UV orientation verified on target backend.

## Common pitfalls

- **Putting `vec3` in a uniform buffer without padding**, causing silent host/GPU stride mismatch.
