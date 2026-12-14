---
name: lua-embedding
description: >
  Embed Lua in a host application: C API stack discipline, userdata and metatables, registry references, calling functions both ways, pcall-based error handling, instruction and memory limits, and notes for .NET hosts such as MoonSharp and NLua.
  Use when a C, C++, Rust, Go, or .NET program runs Lua scripts, exposes host objects to Lua, adds script hooks or mods, or when the user asks about lua_State, lua_pcall, userdata, luaL_ref, MoonSharp, NLua, or script versioning.
---

# Lua embedding

## Purpose

Run Lua inside a host program safely and predictably. The hard parts are the C API stack, object lifetimes across the boundary, errors that unwind, and scripts that must not run forever or use all memory.

## When to use

- Adding a scripting layer to a native or managed application.
- Exposing host objects, callbacks, or events to Lua.
- Choosing an embedding library for a .NET host.
- Designing how script versions and host API versions evolve together.

## Core principles

1. **Keep the stack balanced.** Each C API function documents what it pushes and pops. Write the stack comment on every function that touches it, and check that the top is where you expect.
2. **Errors unwind with longjmp in C Lua.** Use `lua_pcall` or `luaL_dostring`-style calls at every host-to-Lua entry point. Never let a Lua error cross a C++ destructor or a Rust frame without protection.
3. **Hold Lua values only through the registry or userdata.** A raw pointer to a Lua string or table is valid only while it is on the stack. Store long-lived references with `luaL_ref`.
4. **Expose host objects as userdata with a metatable.** Userdata gives the host control over lifetime and methods; never hand Lua a raw pointer to a host object that can be freed.
5. **Bound every script.** Set an instruction budget with a count hook and a memory ceiling with a custom allocator or periodic checks. Scripts are untrusted until proven otherwise.
6. **Version the API, not just the script.** Scripts declare the host API version they need; the host refuses to run scripts it cannot support.

## Workflow

1. Decide the Lua version and build (PUC Lua 5.1, 5.3, 5.4, LuaJIT). Pin it in the build and check the manual for that version's C API, since names such as `lua_newuserdatauv` (5.4) and `lua_newuserdata` (5.1 to 5.3) differ.
2. Create the state, open the libraries you intend to allow, and load scripts with `luaL_loadstring` or `luaL_loadfilex`, then call with `lua_pcall`.
3. Register host functions with `luaL_setfuncs` and create metatables with `luaL_newmetatable`.
4. Add the instruction limit and memory policy before running any untrusted script.
5. Test error paths: a script that errors, a script that loops forever, a host function that raises an error.

## Snippets

Create a state, run a script, and report the error from the stack:

```c
lua_State *L = luaL_newstate();
luaL_openlibs(L);

if (luaL_loadfilex(L, path, "t") != LUA_OK ||
    lua_pcall(L, 0, 0, 0) != LUA_OK) {
    fprintf(stderr, "script error: %s\n", lua_tostring(L, -1));
    lua_pop(L, 1);   /* remove the error message */
}
```

Long-lived reference to a Lua callback:

```c
/* stack: [..., fn] */
int ref = luaL_ref(L, LUA_REGISTRYINDEX);   /* pops fn, returns an integer key */

/* later, to call it: */
lua_rawgeti(L, LUA_REGISTRYINDEX, ref);     /* push fn */
lua_pushinteger(L, 42);
if (lua_pcall(L, 1, 0, 0) != LUA_OK) {
    /* handle lua_tostring(L, -1), then pop */
    lua_pop(L, 1);
}

/* when the host releases it: */
luaL_unref(L, LUA_REGISTRYINDEX, ref);
```

Instruction budget with a count hook (raising an error from a hook is allowed):

```c
static void limit_hook(lua_State *L, lua_Debug *ar) {
    (void)ar;
    luaL_error(L, "instruction budget exceeded");
}

/* before running an untrusted chunk: */
lua_sethook(L, limit_hook, LUA_MASKCOUNT, 1000000);
```

Userdata with a metatable for a host object:

```c
typedef struct { int id; } Handle;

static int handle_id(lua_State *L) {
    Handle *h = (Handle *)luaL_checkudata(L, 1, "host.Handle");
    lua_pushinteger(L, h->id);
    return 1;
}

static const luaL_Reg handle_methods[] = { {"id", handle_id}, {NULL, NULL} };

luaL_newmetatable(L, "host.Handle");   /* pushes the metatable */
lua_pushvalue(L, -1);
lua_setfield(L, -2, "__index");        /* metatable.__index = metatable */
luaL_setfuncs(L, handle_methods, 0);
lua_pop(L, 1);
```

## .NET host notes

- **MoonSharp** is a Lua interpreter written in C#. It is not a binding to PUC Lua, so its language level and standard library coverage differ from the reference Lua; check its documentation for the version it implements. It offers script-level sandboxing options and a way to register host types, but confirm the exact options in the version you ship.
- **NLua** binds to a native Lua library (PUC Lua or LuaJIT, depending on the native build). Behavior matches that native version. Native library distribution per platform is your responsibility.
- Whichever library you choose, marshal objects deliberately, dispose native states, and surface script errors as host exceptions with the script name and line.

## Checklist

- [ ] Every stack-touching function documents its push and pop effects.
- [ ] Every host-to-Lua call goes through `lua_pcall` (or the library equivalent) and handles the error.
- [ ] Long-lived Lua values are held with `luaL_ref` and released with `luaL_unref`.
- [ ] Host objects are exposed as userdata whose lifetime the host controls.
- [ ] Untrusted scripts run under an instruction budget and a memory policy.
- [ ] Scripts declare a host API version, and the host checks it before running.

## Common pitfalls

- **Raw `const char *` from `lua_tostring` after pop.** The string may be collected; copy it if you keep it.
- **Forgetting the count hook is per thread.** `lua_sethook` applies to one `lua_State`; coroutines need their own hook.
- **Errors thrown through C++ or Rust frames.** `longjmp` skips destructors and drop code; wrap calls or use the library's error API.
- **Stack growth.** Long loops in C that push values need `lua_checkstack` or they overflow the C stack slots.
- **Mixing states.** Values from one `lua_State` cannot be used in another; use the registry of the right state.
- **Garbage collection during a pointer hold.** Holding a pointer to userdata memory across a call back into Lua is unsafe if Lua may collect that object.
- **Trusting script-provided file paths or modules.** Restrict `require` and file loading to your own search paths.
