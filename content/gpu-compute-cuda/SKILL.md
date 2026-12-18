---
name: gpu-compute-cuda
description: >
  Write fast GPU compute kernels in CUDA, HLSL/GLSL compute, or WGSL: thread-block/workgroup sizing, coalesced global memory access, shared memory, bank conflicts, and barriers. Use when writing parallel GPU kernels.
---

# GPU compute and CUDA

## Purpose

Maximize GPU memory bandwidth and occupancy while avoiding race conditions and bank conflicts.

## When to use

- Writing `.cu`/`.cuh` CUDA kernels or `@compute` / `[numthreads(...)]` shaders.

## Core principles

1. **Ensure coalesced global memory reads:** adjacent threads in a warp/wavefront should access adjacent memory addresses.
2. **Stage reused tile data in shared/workgroup memory** and synchronize with `__syncthreads()` / `workgroupBarrier()`.
3. **Avoid divergent barriers:** every thread in a block/workgroup must reach a barrier or none.
4. **Choose workgroup sizes as multiples of warp/wavefront size** (32 on NVIDIA, 64 on AMD; e.g. 64, 128, 256).

## Workflow

1. Check bounds (`if (idx >= N) return;`) before global memory access, but after/outside shared-memory barriers if threads participate in loading.
2. Verify with `compute-sanitizer` (CUDA) or RenderDoc/Nsight.

## Snippets

```cuda
__global__ void scale_kernel(const float* __restrict__ in, float* __restrict__ out, float s, int n) {
    int idx = blockIdx.x * blockDim.x + threadIdx.x;
    if (idx < n) {
        out[idx] = in[idx] * s;
    }
}
```

## Checklist

- [ ] Global memory accesses are coalesced along `threadIdx.x`.
- [ ] Shared-memory barriers are never inside thread-divergent branches.

## Common pitfalls

- **Putting `__syncthreads()` after an early `if (idx >= n) return;`** (deadlocks partial blocks).
