---
name: lua-idioms
description: >
  Write idiomatic Lua 5.x code: tables as the core structure, metatables and __index, closures, varargs, coroutines, require-based modules, local by default, string patterns, and integer versus float semantics.
  Use when writing or reviewing Lua modules or scripts, designing a table-based API, using metatables for classes, handling strings or varargs, or when the user asks about Lua idioms, Lua 5.1 to 5.4 differences, or LuaJIT language notes.
---

# Lua idioms

## Purpose

Write Lua that is small, local, and predictable. Lua has few features, so the idioms are about how tables, functions, and modules are shaped, and about knowing which behaviors changed between versions.

## When to use

- Writing a Lua module, a game script, a config file, or a plugin.
- Reviewing Lua code that leaks globals, misuses `#` on sparse tables, or copies class patterns from other languages without care.
- Porting code between Lua 5.1, 5.2, 5.3, 5.4, and LuaJIT.

## Core principles

1. **`local` by default.** A global is a hidden dependency. Declare every variable `local` unless it is a deliberate global, and cache frequently used library functions in locals.
2. **Tables are the structure.** Arrays, records, sets, namespaces, and objects are all tables. Choose the shape by how you index it.
3. **Modules return a table.** `require` caches the return value once. Do not write to `_G` from a module.
4. **Use metatables for behavior, not for hidden state.** `__index` provides methods and defaults; keep the data in plain fields.
5. **Check the version.** Lua 5.1 and LuaJIT lack integer subtypes, `goto` (LuaJIT has it), `utf8`, and `_ENV`. Read the manual of the version you target.
6. **Prefer `table.concat` over repeated `..` in loops.** Repeated concatenation copies the whole string each time.

## Workflow

1. Identify the target runtime (PUC Lua 5.1, 5.3, 5.4, LuaJIT, or an embedder's Lua). Record it in the module header comment.
2. Write the module as a local table with functions, returned at the end.
3. Cache globals: `local insert, concat = table.insert, table.concat`.
4. Run `luacheck` with the project's configuration to catch accidental globals and unused variables (see `lua-testing-busted`).
5. Test on the lowest version you claim to support.

## Snippets

Module pattern:

```lua
local M = {}

local function clamp(x, lo, hi)
  if x < lo then return lo elseif x > hi then return hi end
  return x
end

function M.health(current, max)
  return clamp(current / max, 0, 1)
end

return M
```

Class with `__index` and data in fields:

```lua
local Point = {}
Point.__index = Point

function Point.new(x, y)
  return setmetatable({ x = x, y = y }, Point)
end

function Point:length2()
  return self.x * self.x + self.y * self.y
end

Point.__eq = function(a, b) return a.x == b.x and a.y == b.y end
Point.__tostring = function(p) return ("(%g, %g)"):format(p.x, p.y) end
```

Varargs without allocating a table each call when only one or two are needed:

```lua
local function first_and_count(...)
  local n = select("#", ...)  -- counts nil arguments correctly
  return (...), n
end

local function pack_args(...)
  return { n = select("#", ...), ... }  -- keeps trailing nils; table.pack does the same
end
```

Integer versus float (5.3 and later; LuaJIT and 5.1 use doubles only):

```lua
print(7 // 2, 7 / 2)            -- 3   3.5
print(math.type(1), math.type(1.0), math.type("1"))  -- integer float nil
print(1 == 1.0)                 -- true
print(math.tointeger(3.0))      -- 3; nil when not representable
```

Closures for private state:

```lua
local function counter()
  local n = 0
  return function()
    n = n + 1
    return n
  end
end
```

Building strings:

```lua
local parts = {}
for i = 1, 1000 do
  parts[#parts + 1] = tostring(i)
end
local s = table.concat(parts, ",")
```

## Version differences to check

- `setfenv`, `getfenv`, `module`, `unpack` (global), and `loadstring` exist in 5.1 and LuaJIT, not in 5.2 and later. Use `load` with an `env` argument and `_ENV` where available.
- `load` takes a fourth `env` argument in 5.2 and later; `mode` controls text or binary chunks.
- Integer division `//`, bitwise operators, and `utf8` exist in 5.3 and later.
- `goto` exists from 5.2 on, and LuaJIT supports it as an extension.
- `__gc` on tables works from 5.2; `__close` and `<const>`/`<close>` locals are 5.4 features.
- `#t` is only well defined for sequences without holes. Do not depend on it for sparse tables.

## Checklist

- [ ] No accidental globals (`luacheck` reports zero warnings for globals).
- [ ] Modules return a table and do not modify `_G`.
- [ ] Library functions used in loops are cached in locals.
- [ ] Integer and float results are formatted or converted deliberately.
- [ ] `#` is used only on sequences; sparse data uses explicit counts.
- [ ] The target Lua version is stated and the code was run on it.

## Common pitfalls

- **Forgetting `local`.** A missing `local` in a function silently writes a global shared by every module.
- **Using `#` after `t[k] = nil` in the middle.** The border is undefined; track length explicitly.
- **Thinking `nil` in a table is a value.** Assigning `nil` removes the key; store a sentinel if you need "present but empty".
- **Confusing `:` and `.`.** `obj:method(a)` passes `obj` as `self`. Define with `function obj:method(a)`.
- **String patterns treated as regular expressions.** Lua patterns have no alternation and no `{n,m}`. Use several `find` calls or a small parser.
- **`pairs` order assumed stable.** Iteration order is unspecified; sort keys when output must be deterministic.
- **Integer overflow surprises in 5.3+.** Integers wrap around; use floats for very large values when exact integers are not needed.
- **Modifying a table while iterating it with `pairs`.** Only assigning to existing fields or clearing them is safe; adding keys is undefined.
