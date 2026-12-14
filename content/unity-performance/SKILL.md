---
name: unity-performance
description: >
  Diagnose and improve Unity performance: Profiler and Frame Debugger workflow, GC allocations, draw calls with SRP Batcher and GPU instancing, physics settings, per-frame update cost, Canvas rebuilds, texture and mesh import settings, memory, and mobile targets measured on the device.
  Use when a Unity game stutters, drops frames, runs out of memory, has high draw calls or GC spikes, when asked to optimise, profile or cut build size, or when a mobile or console build is too slow.
---

# Unity performance

Performance work in Unity starts with measurement on the target device, not with guesses. The Profiler shows where time and memory go; the Frame Debugger shows why the GPU does what it does. Change one thing, measure again, and keep the change only when the numbers improve.

## When to use

- Frame rate drops, hitches, or a stutter when a particular thing happens.
- Garbage collection spikes, rising memory, or out-of-memory crashes.
- High draw call or SetPass counts, or a slow GPU frame.
- Before a release, on a low-end phone or a console devkit.

## Core principles

1. Measure first, on a Development Build with the Profiler connected, on the real target device. Editor numbers mislead, especially for mobile.
2. Fix the biggest cost first. A 2 ms saving on a 30 ms frame matters less than a single 15 ms spike.
3. Budget per frame: at 60 FPS you have about 16.7 ms for everything, CPU and GPU together. Confirm the target frame rate in the project plan.
4. Keep the change that proves itself in the Profiler, and record the numbers.

## Workflow

1. Build a Development Build for the target. Enable "Autoconnect Profiler" and "Deep Profile" only when needed, because deep profiling adds large overhead.
2. Reproduce the problem in a fixed scene, with a fixed input path if possible.
3. Open Window > Analysis > Profiler. Find the frame spike, then read the CPU timeline, GC Alloc column and Rendering section.
4. Add custom markers around your own code to see its share of time.
5. Open the Frame Debugger to see each draw call and why it breaks a batch.
6. Make one change, measure on the same scene and device, and compare.

```csharp
using Unity.Profiling;
using UnityEngine;

public class SpawnSystem : MonoBehaviour
{
    private static readonly ProfilerMarker SpawnMarker = new("Game.Spawn");

    public void Tick()
    {
        using (SpawnMarker.Auto())
        {
            // work measured under "Game.Spawn" in the Profiler
        }
    }
}
```

## Garbage collection

- Avoid allocating in per-frame code: string concatenation, `new` arrays and lists, boxing into `object`, closures created each frame, LINQ, and `new WaitForSeconds` in loops.
- Update text only when the value changes. Prefer `TMP_Text.SetText` with format arguments over string concatenation.
- Iterate with `for` loops or with `foreach` over `List<T>` or arrays, which use struct enumerators. Iterating an interface like `IEnumerable<T>` boxes the enumerator.
- Use `NonAlloc` physics queries (`Physics.RaycastNonAlloc`, `Physics.OverlapSphereNonAlloc`) with a reused buffer.
- Check Player Settings > Other Settings > Use Incremental GC (Unity 2018.3 and later) if GC spikes remain; it spreads collection across frames.

## Draw calls and batching

- Use the SRP Batcher with URP or HDRP and shaders that are compatible with it. Check the Frame Debugger and the Game view Stats overlay for batch count and SetPass calls.
- Share materials. Reading `renderer.material` creates an instance; use `sharedMaterial` for reads, and `MaterialPropertyBlock` for per-object colour or values without new materials.
- GPU instancing helps many copies of one mesh with one material. Enable it on the material.
- Static batching trades memory for fewer draw calls: mark only objects that never move, and check the build size.
- Pack UI and small sprites into atlases. Fewer textures mean fewer batch breaks.
- Reduce overdraw from transparent layers and full-screen effects.

## Physics

- Use Physics Settings: Fixed Timestep (default 0.02 s), Default Solver Iterations, and Auto Simulation. Lower iteration counts are cheaper but less stable, so test the result.
- Set the Layer Collision Matrix so layers that never collide are unchecked.
- Prefer primitive or convex colliders on dynamic objects; avoid non-convex mesh colliders on moving objects.
- Let resting bodies sleep, and avoid moving Transforms of physics bodies every frame.

## Update cost

- Remove empty `Update` methods: Unity still calls them.
- For large numbers of objects, run one manager's `Update` over a list rather than thousands of MonoBehaviour updates.
- Spread expensive work over frames (a timer, or a queue processed a few items per frame).

## Canvas and UI

- Each change inside a Canvas rebuilds the whole canvas. Split a frequently changing HUD into its own Canvas, and keep static UI on another.
- Layout groups and ContentSizeFitter recalculate on change; avoid them on content that updates often.
- Turn off Raycast Target on graphics that do not need clicks.
- Prefer `RectMask2D` over `Mask` when it does the job; `Mask` uses the stencil buffer.

## Import settings

- Textures: set maximum size to what the screen needs; choose a platform override compression (ASTC on most modern mobile, check your target); turn off mip maps for UI sprites; turn off Read/Write unless a script reads the pixels.
- Meshes: turn off Read/Write unless needed at runtime; enable mesh compression where the artists accept the loss.
- Audio: choose Load Type (Decompress on Load, Compressed In Memory, or Streaming) by clip length and how often it plays.
- Check the build report and the Memory Profiler package (`com.unity.memoryprofiler`) for what is actually in memory.

## Memory

- Release Addressables handles and unload unused scenes; see the architecture skill for the pattern.
- `Resources.UnloadUnusedAssets()` causes a hitch. Call it in a loading screen, not during play.
- Keep large assets out of the `Resources` folder, because everything there is included in the build.

## Mobile and target devices

- Test on the lowest device you ship to, on battery, after several minutes of play. Thermal throttling changes the frame rate over time.
- Set `Application.targetFrameRate` and VSync explicitly, and match them to the device's display rate.
- Use IL2CPP for release builds on platforms that need it, and measure build size and startup time.

## Checklist

- [ ] Problem reproduced on a Development Build on the target device.
- [ ] Profiler capture saved with the scene and device named.
- [ ] No per-frame allocation in the hot path (GC Alloc column is zero).
- [ ] Draw calls and SetPass counts recorded before and after.
- [ ] Import settings checked for textures, meshes and audio.
- [ ] Canvas split by update frequency.

## Common pitfalls

- Optimising the Editor instead of the device.
- Using `renderer.material` in a loop, which creates a material per object.
- Leaving Deep Profile on, which distorts the numbers.
- Mesh colliders on moving objects.
- Calling `Resources.UnloadUnusedAssets` every frame.
- Trusting one capture; repeat it and check the variance.
