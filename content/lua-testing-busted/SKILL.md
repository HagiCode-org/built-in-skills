---
name: lua-testing-busted
description: >
  Test Lua code with busted and luassert: spec file structure, before_each and after_each, spies and stubs, asynchronous tests, coverage with luacov, linting with luacheck, and testing embedded scripts.
  Use when adding or running Lua unit tests, writing busted spec files, checking Lua coverage, configuring luacheck, or testing Lua scripts that run inside a host application. Also triggers on busted, luassert, spec/, luacov, luacheck, or Lua test runner.
---

# Lua testing with busted

## Purpose

Give Lua code a fast, readable test suite using busted (the test runner) and luassert (the assertion and mocking library), plus luacov for coverage and luacheck for static checks. The suite should describe behavior in plain words and run the same way locally and in CI.

## When to use

- Starting tests for a Lua library, a game script, or a module set.
- Testing code that depends on other modules, which needs spies or stubs.
- Measuring coverage or linting in CI.
- Testing Lua scripts that a host runs, by driving them from busted with a fake host API.

## Core principles

1. **One behavior per `it`.** Name the `describe` after the unit and the `it` after the behavior, written as a sentence.
2. **Put fixtures in `before_each`.** Each test starts from a fresh state; shared mutable setup in `describe` leaks between tests.
3. **Test through the public module table.** Require the module the way the rest of the code does, and avoid reaching into locals.
4. **Fake the boundary, not the unit.** Stub the host functions or I/O that the unit calls. Do not stub the function under test.
5. **Keep the test runner configuration in the repository.** Put settings in a `.busted` file so `busted` with no arguments does the right thing.
6. **Check the busted and luassert version.** Their APIs (async helpers, spy syntax, coverage flags) have changed across releases; confirm against the docs for the installed version.

## Workflow

1. Install with LuaRocks: `busted`, `luacheck`, and `luacov` for coverage, at the versions the project pins.
2. Lay out the tree: library code in `src/` (or the project's own path), tests in `spec/` with names ending `_spec.lua`.
3. Write the first `describe` and `it`, run `busted`, and watch it fail for the right reason.
4. Add spies and stubs only where the behavior depends on a call.
5. Run `busted --coverage`, then `luacov` to produce the coverage report, and `luacheck src spec` for lint, with the same versions in CI.

## Snippets

Spec structure with fixtures:

```lua
-- spec/inventory_spec.lua
local inventory = require("inventory")

describe("inventory", function()
  local inv

  before_each(function()
    inv = inventory.new({ capacity = 2 })
  end)

  it("adds items until capacity is reached", function()
    assert.is_true(inv:add("sword"))
    assert.is_true(inv:add("shield"))
    assert.is_false(inv:add("potion"))
  end)

  it("reports its count", function()
    inv:add("sword")
    assert.are.equal(1, inv:count())
  end)
end)
```

Spies to check calls, and a stub for a host function:

```lua
describe("notifier", function()
  it("calls the host logger once per event", function()
    local host = { log = function() end }
    local spy_log = spy.on(host, "log")

    local notifier = require("notifier").new(host)
    notifier:emit("ready")

    assert.spy(spy_log).was.called(1)
    assert.spy(spy_log).was.called_with("ready")
  end)

  it("returns a stubbed value from a dependency", function()
    local clock = { now = function() return 0 end }
    stub(clock, "now").returns(42)

    assert.are.equal(42, require("timer").elapsed_since(clock, 0))
    assert.stub(clock.now).was.called()
  end)
end)
```

Testing a script that a host runs, with a fake host API:

```lua
describe("mod script", function()
  it("spawns exactly one entity with the expected name", function()
    local spawned = {}
    local env = { spawn = function(name) spawned[#spawned + 1] = name end }

    local chunk = assert(loadfile("mods/spawner.lua", "t", env))
    chunk()

    assert.are.same({ "goblin" }, spawned)
  end)
end)
```

Configuration file for the runner (`.busted`):

```lua
return {
  default = {
    ROOT = { "spec" },
    pattern = "_spec",
    coverage = false,
  },
}
```

Luacheck configuration (`.luacheckrc`), keeping test globals explicit:

```lua
std = "lua54"              -- or "lua51" / "luajit" to match the target
files["spec"] = { std = "+busted" }
max_line_length = 120
```

## Async tests

For callbacks or timers, use busted's async helper, but check its API in the docs for the installed version. Always wait for an explicit completion signal with a timeout, and fail on timeout.

## Coverage and lint

```bash
busted                 # run specs
busted --coverage      # writes luacov.stats.out (requires luacov)
luacov                 # reads luacov.stats.out and writes luacov.report.out
luacheck src spec     # static checks: globals, unused variables, shadowing
```

## Checklist

- [ ] Every spec file ends in `_spec.lua` and lives under `spec/`.
- [ ] `it` descriptions read as behavior sentences.
- [ ] Async tests fail on timeout rather than passing when nothing ran.
- [ ] `busted`, `luacheck`, and coverage run in CI with pinned versions.
- [ ] Embedded-script tests drive the script through a fake host API, not a real game or application.

## Common pitfalls

- **Global state between tests.** Module-level caches persist across `it` blocks; reset them in `before_each` or reload the module.
- **Asserting on implementation details.** Check outputs and calls that matter to the caller.
- **Stubbing the unit under test.** The test then proves nothing.
- **Treating coverage as correctness.** Executed lines can still be wrongly checked; assert on results.
- **Tests that pass with zero assertions.** Keep at least one assertion per `it`.
