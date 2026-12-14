---
name: luajit-ffi-performance
description: >
  Write fast LuaJIT code: JIT-friendly patterns, avoiding NYI operations and trace aborts, preallocating tables, ffi.cdef, ffi.new and ffi.gc lifetimes, struct layout, FFI callback pitfalls, and profiling with -jv and -jp.
  Use when optimizing LuaJIT hot loops, using the LuaJIT FFI to call C libraries or manage C structs, diagnosing trace aborts or interpreter fallbacks, or when the user asks about LuaJIT performance, ffi.cdef, ffi.gc, NYI, or -jv output.
---

# LuaJIT FFI and performance

## Purpose

Keep LuaJIT code on compiled traces and keep FFI memory correct. The JIT compiles hot loops only when the code shape is stable and the operations are supported; the FFI lets Lua use C structs and functions without a binding layer, and it puts memory lifetime in your hands.

## When to use

- A LuaJIT loop is slower than expected, or `-jv` shows aborts or "NYI" messages.
- Calling C libraries, reading binary data, or passing structs through `ffi`.
- Reviewing FFI code for leaks, dangling pointers, or callbacks that crash.

## Core principles

1. **Measure with the JIT's own tools.** `luajit -jv script.lua` logs trace starts, stops, and aborts. `-jp` samples the profiler. Guess nothing.
2. **Keep hot code monomorphic.** Same types, same table shapes, same call sites. Mixed types create side traces or fallback.
3. **Avoid NYI and trace-abort constructs in hot loops.** Check the LuaJIT wiki's list of not-yet-implemented functions for your version, and move unsupported work outside the loop.
4. **Preallocate.** Use `table.new` and `table.clear` (LuaJIT 2.1 extensions via `require`) so arrays do not resize inside the loop.
5. **Own FFI memory explicitly.** `ffi.new` returns garbage-collected cdata; `malloc` returns raw memory you must free. Attach `ffi.gc` to raw pointers.
6. **Callbacks are expensive and fragile.** A callback from C into Lua must not block, must not raise Lua errors across C frames, and should be created once and kept referenced.

## Workflow

1. Run the workload with `luajit -jv main.lua` and look for `abort`, `NYI`, and frequent `trace` lines.
2. Profile with `luajit -jp=vf main.lua` (sampling profiler, verbose function output). Find the hot function, not the hot line only.
3. Fix one issue: hoist a call out of the loop, replace a NYI call, or make a table shape consistent.
4. Re-run `-jv` to confirm the trace now compiles and stays linked.
5. For FFI code, check every allocation has an owner and a release path, and test with repeated calls under a memory check.

## Snippets

Preallocated arrays and cached library functions:

```lua
local new_tab = require("table.new")
local floor = math.floor

local function histogram(values, buckets)
  local counts = new_tab(buckets, 0)   -- array part sized up front
  for i = 1, #values do
    local b = floor(values[i] * buckets) + 1
    counts[b] = counts[b] + 1
  end
  return counts
end
```

FFI structs, declared once:

```lua
local ffi = require("ffi")

ffi.cdef[[
typedef struct { double x, y; } vec2_t;
]]

local out = ffi.new("vec2_t[?]", 1024)   -- reused buffer; freed with the cdata
for i = 0, 1023 do
  out[i].x = i
  out[i].y = i * 0.5
end
```

Raw C memory with `ffi.gc` for release:

```lua
ffi.cdef[[
void *malloc(size_t n);
void free(void *p);
]]

local function alloc_bytes(n)
  local p = ffi.C.malloc(n)
  if p == nil then error("malloc failed") end
  return ffi.gc(p, ffi.C.free)   -- free runs when the cdata is collected
end

local buf = alloc_bytes(4096)
```

Keep a callback alive and avoid errors across the boundary:

```lua
local cb_t = ffi.typeof("int (*)(int)")
local function on_value(v)
  -- must not error; return a plain number
  return v * 2
end
local cb = ffi.cast(cb_t, on_value)   -- keep this reference for as long as C may call it
-- later: cb:free() when C no longer holds the pointer
```

## Performance notes

- Prefer `ffi` arrays of numbers over Lua tables for large numeric data; they avoid per-element boxing.
- 64-bit integers are cdata (`int64_t`, `uint64_t`) in LuaJIT and cannot be mixed with Lua numbers in every operation. Use `tonumber` or the `ffi` helpers explicitly at the boundary.
- String building in hot code: write into a `ffi` buffer or use `table.concat`; repeated `..` copies.
- Avoid creating closures inside hot loops; create them once outside.
- Keep `pcall` out of innermost loops unless the trace output shows it compiles on your version.

## Checklist

- [ ] `-jv` shows the hot loop compiling and no repeated aborts for the same reason.
- [ ] No NYI function is called inside the hot path (verified against the wiki for the version in use).
- [ ] Tables in hot code are preallocated or created with consistent shapes.
- [ ] Every `malloc` or external pointer has an owner and a `free` path or an `ffi.gc` finalizer.
- [ ] `ffi.cdef` declarations match the C headers exactly, including `const` and struct padding.
- [ ] Callbacks do not raise errors across C frames and are kept referenced.

## Common pitfalls

- **Assuming `ffi.gc` frees on time.** Finalizers run when the GC decides. Free large buffers explicitly when you can.
- **Double free.** Calling `free` manually and also attaching `ffi.gc` frees twice. Pick one owner; use `ffi.gc(p, nil)` to detach.
- **Struct layout mismatch.** Padding and alignment must match the C compiler's output. Mirror the header and check `ffi.sizeof` and `ffi.offsetof`.
- **Dangling pointers from `ffi.new` scope.** A pointer into a `ffi.new` buffer is invalid once the cdata is collected. Keep the cdata referenced while C uses the pointer.
- **Callbacks collected early.** A callback object not referenced by Lua gets collected while C still holds the function pointer, causing a crash.
- **Errors inside callbacks.** A Lua error unwinding through C frames can corrupt state; catch errors inside the callback and return a status code.
- **Trace thrash from type changes.** Passing an integer one time and a float the next splits traces; normalize inputs at the entry point.
- **Version assumptions.** LuaJIT 2.0 and 2.1 differ in extensions and NYI coverage; check the version and its wiki page.
