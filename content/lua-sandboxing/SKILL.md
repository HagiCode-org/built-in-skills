---
name: lua-sandboxing
description: >
  Sandbox untrusted Lua scripts, such as game mods or user plugins: restricted environments through load and _ENV, whitelisting the standard library, removing os, io, load and debug, instruction and memory limits, metatable leaks, bytecode loading dangers, API surface design, and testing the sandbox.
  Use when running third-party or user-written Lua inside a host, designing a mod API, or when the user asks about Lua sandbox, untrusted scripts, setfenv replacement, _ENV environments, bytecode safety, or limiting a script's CPU and memory.
---

# Lua sandboxing

## Purpose

Let untrusted Lua code run inside a host while it can only reach the functions the host chose to expose, cannot run forever, cannot exhaust memory, and cannot load code the host has not checked. A Lua sandbox is a set of deliberate omissions, and each omission needs a test.

## When to use

- Running mods, plugins, or user-submitted scripts.
- Designing the API a script sees: what it can read, change, or call.
- Reviewing a sandbox for escape paths, or after a security report about a script.

## Core principles

1. **Default deny.** Start from an empty environment and add named functions. Never start from `_G` and remove things; you will miss some.
2. **Load every chunk with an explicit environment and text mode.** `load(src, name, "t", env)` ensures the chunk uses your table as its globals and that bytecode is rejected.
3. **Never pass the real `_G`, `package`, `debug`, `io`, `os`, or `load` into the environment.** Each of them is an escape or a resource hazard.
4. **Expose host capabilities as a narrow API.** Give scripts functions that take plain values and return plain values. Do not give them host objects with mutable methods they can reach through metatables.
5. **Bound time and memory.** CPU limits come from count hooks; memory limits come from the host's allocator or periodic checks. A sandbox without limits is only a namespace.
6. **Test the sandbox like a product.** Keep a suite of hostile scripts that must fail in a specific, contained way.

## Workflow

1. List the capabilities scripts truly need. Write them down as host functions with signatures.
2. Build the environment table from those functions only, and copy any library tables you need as filtered tables (for example `math` with everything, `string` without `dump`).
3. Load every script with `load(source, "=mod:" .. name, "t", env)`. Reject the chunk if `load` returns `nil`.
4. Run it under `pcall`, with an instruction limit and a memory check set up before the call.
5. Write hostile-script tests (below), run them in CI, and rerun after any API change.

## Snippets

Restricted environment with a whitelist:

```lua
local function make_env(host)
  return {
    math = { floor = math.floor, max = math.max, min = math.min, abs = math.abs },
    string = { format = string.format, sub = string.sub, len = string.len },
    table = { insert = table.insert, concat = table.concat },
    print = function(...) host.log(...) end,   -- routed to the host, not stdout
    spawn = host.spawn_entity,                 -- one narrow host function
  }
end

local function run_mod(source, name, host)
  local env = make_env(host)
  local chunk, err = load(source, "=mod:" .. name, "t", env)
  if not chunk then return false, err end
  return pcall(chunk)
end
```

Instruction budget per call (count hooks are per thread; set it on the thread that runs the script):

```lua
local function with_budget(fn, budget)
  local steps = 0
  debug.sethook(function()
    steps = steps + 1
    if steps > budget then error("instruction budget exceeded", 0) end
  end, "", 1000)           -- hook every 1000 VM instructions
  local ok, err = pcall(fn)
  debug.sethook()          -- clear the hook; the host itself uses the debug library
  return ok, err
end
```

Rejecting bytecode from a source you did not compile:

```lua
-- Only "t" (text) chunks. Bytecode is never accepted from mods.
local chunk, err = load(untrusted_bytes, "=mod", "t", env)
```

Plain-value API boundary:

```lua
-- Host side: copy into a plain table so the script cannot mutate host state.
local function snapshot(entity)
  return { id = entity.id, hp = entity.hp, x = entity.x, y = entity.y }
end
```

## Escape paths to close

- **`debug` library**: `debug.getupvalue`, `debug.getregistry`, `debug.getmetatable` and `debug.sethook` expose internals. Omit it from the environment.
- **`getmetatable("")`**: the string metatable is shared by all strings. If a script can reach it and it is the real one, it can change string behavior for everything. Do not expose `getmetatable`, or return a copy.
- **`string.dump`**: produces bytecode that a text-only sandbox must never accept back. Omit it.
- **`load`, `loadstring`, `dofile`, `loadfile`, `require`**: each reads code from outside the sandbox. Omit them, or provide a host version that only reads from an allow-listed mod folder.
- **`rawset`, `rawget`, `setmetatable`**: safe only if the tables they reach are the sandbox's own. Expose them only with that guarantee.
- **Host objects returned to scripts**: a method table on a host object gives the script a path to everything that object can reach. Wrap them.
- **Coroutines**: a count hook set on the main thread does not apply to coroutines created by the script. Create them through a host function that sets the hook on each new thread, or disallow `coroutine.create` and `coroutine.wrap`.

## Checklist

- [ ] The environment is built from an allow-list, not from `_G`.
- [ ] Every chunk is loaded with an explicit environment and mode `"t"`.
- [ ] `os`, `io`, `debug`, `package`, `load`, `dofile`, `require`, and `string.dump` are absent or host-replaced.
- [ ] Each host function takes and returns plain values; no mutable host objects leak in.
- [ ] Instruction budget and memory policy are active for every call, including coroutines.
- [ ] Hostile-script tests cover infinite loops, huge allocations, bytecode input, and metatable access.
- [ ] Version notes: `setfenv` is absent in 5.2 and later; on 5.1 and LuaJIT the environment mechanism differs, so check the implementation you use.

## Hostile test suite

Keep these cases as tests and expect each one to fail in a contained way:

- `while true do end` must stop by the budget, not hang the host.
- `local t = {} while true do t[#t + 1] = string.rep("x", 1e6) end` must stop by the memory policy.
- `return os.execute("...")` must be a nil global, not a function.
- `return debug.getregistry()` must be a nil global.
- `return getmetatable("").__index` must not reach real libraries.
- Bytecode input (a string starting with the `\27Lua` signature) must fail to load.
- A coroutine that loops forever must be stopped by the budget.

## Common pitfalls

- **Blacklisting instead of whitelisting.** New library functions in a later version appear automatically in a copied `_G`.
- **Setting `_ENV` after loading.** Set the environment through `load`; swapping it later can miss upvalues already captured.
- **Assuming a count hook limits native work.** A single call into a host function that loops is not counted; keep host functions bounded.
- **Trusting `pcall` as a sandbox.** It catches errors, not escapes or infinite loops.
- **Giving scripts real file paths.** A path from a script is an attack surface; resolve names through a host table.
- **Leaking host errors.** Error messages can reveal host paths; rewrite them before showing players or users.
- **Forgetting that the host also runs Lua.** Clearing a hook or changing the shared string metatable inside the sandbox affects the host.
