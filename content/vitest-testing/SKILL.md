---
name: vitest-testing
description: >
  Write and maintain tests with Vitest: configuration, mocking modules, timers and dates, async assertions, DOM environments,
  snapshot discipline, coverage, fast feedback loops and avoiding flaky tests. Use when adding or fixing Vitest tests, setting up
  vitest.config, mocking a module or fetch, or diagnosing a flaky test. Triggers: vitest, vi.mock, vi.fn, vi.spyOn, fake timers,
  vi.useFakeTimers, toMatchInlineSnapshot, coverage v8, jsdom, happy-dom, flaky test.
---

# Vitest Testing

Write tests that are fast, independent and precise, so a failing test points at one behaviour.

## When to use

- Adding tests to a TypeScript or JavaScript project that uses Vitest.
- Setting up `vitest.config.ts` or per-file environments.
- Mocking modules, network calls, timers or the system clock.
- Investigating a test that passes alone and fails in the full run, or the reverse.

## Core principles

- Test behaviour through public functions. Mock at boundaries (network, filesystem, clock, other services), not inside the unit under test.
- Each test sets up its own state and cleans up after itself. Order must not matter.
- Check the Vitest version (`npx vitest --version`) and its docs before copying an API. Options such as `environmentMatchGlobs` and reporter settings have changed across releases.
- A green run with a fake or over-mocked dependency proves little. Keep a few tests against real implementations where the risk is.

## Configuration

```ts
// vitest.config.ts
import { defineConfig } from "vitest/config";

export default defineConfig({
  test: {
    include: ["test/**/*.test.ts"],
    environment: "node",
    clearMocks: true,
    restoreMocks: true,
    sequence: { shuffle: true }, // surfaces order dependence early
    coverage: { provider: "v8", include: ["src/**/*.ts"] },
  },
});
```

- `restoreMocks: true` restores spies and resets mock implementations between tests, which removes most cross-test leaks.
- Coverage needs its provider package installed (`@vitest/coverage-v8`).
- Use `vitest` (watch) while developing and `vitest run` in CI, which exits after one pass.

## Mocking a module

```ts
import { expect, it, vi } from "vitest";
import { sendReceipt } from "./mailer";
import { checkout } from "./checkout";

vi.mock("./mailer", () => ({ sendReceipt: vi.fn().mockResolvedValue(undefined) }));

it("sends a receipt after payment", async () => {
  await checkout({ total: 10 });
  expect(sendReceipt).toHaveBeenCalledWith(expect.objectContaining({ total: 10 }));
});
```

- `vi.mock` is hoisted above imports. To reference a variable inside the factory, create it with `vi.hoisted`.
- Mock the module path the code under test imports, exactly as written in that file.
- `vi.spyOn` works on object methods. It cannot redefine ES module namespace exports, so mock the module instead.
- For `fetch`, stub the global with `vi.stubGlobal("fetch", vi.fn(...))` and restore it in `afterEach`, or use a request-mocking library.

## Timers and dates

```ts
import { afterEach, beforeEach, expect, it, vi } from "vitest";

beforeEach(() => {
  vi.useFakeTimers();
  vi.setSystemTime(new Date("2026-01-01T00:00:00Z"));
});
afterEach(() => vi.useRealTimers());

it("retries after one second", async () => {
  const attempt = vi.fn().mockRejectedValueOnce(new Error("busy")).mockResolvedValueOnce("ok");
  const pending = retry(attempt, { delayMs: 1000 });
  await vi.advanceTimersByTimeAsync(1000);
  await expect(pending).resolves.toBe("ok");
});
```

Use the async advance variant when promises must settle between timer steps.

## Async and error assertions

- Always `await` or `return` the assertion. An unawaited `expect(promise).rejects` passes silently.
- Use `await expect(fn()).rejects.toThrow(/not found/)` for expected failures.
- In `try/catch` style tests, call `expect.assertions(n)` so a missing throw fails.
- Wait for a condition with `await vi.waitFor(() => expect(list).toHaveLength(2))` instead of a fixed sleep.

## DOM environments

- Keep the default `node` environment. Opt in per file with a docblock: `// @vitest-environment jsdom` (or `happy-dom`). Install the environment package first.
- Test components through user-facing queries and events, for example Testing Library, rather than internal state.

## Snapshots

- Prefer explicit assertions. Use snapshots for stable serialized output, such as a generated file or a small rendered structure.
- Prefer `toMatchInlineSnapshot` for small values, so the expectation is visible in review.
- Read every snapshot diff. Never run `vitest -u` to make a failure disappear without knowing why it changed.
- Do not snapshot timestamps, random ids or whole pages.

## Flaky test avoidance

- Remove real timers, real network and real randomness from unit tests. Seed or inject them.
- Do not depend on test order or on state left by another file. The shuffle option helps find this.
- Do not hide a flake with `retry`. Treat a retry as a ticket: find the cause and record it.
- Avoid assertions on exact timing; assert on the outcome.

## Fast feedback

- `vitest --changed` (or `vitest related <file>`) runs only tests affected by the change, when your setup supports it.
- Use `--bail 1` in CI to stop early on the first failure when speed matters more than the full report.
- Type check separately with `tsc --noEmit` or Vitest's typecheck mode, since `vitest run` strips types.

## Checklist

- [ ] `restoreMocks` and `clearMocks` on, or each test restores what it changes
- [ ] Every async assertion is awaited or returned
- [ ] Timers and the clock are faked when time matters
- [ ] No snapshot of volatile data
- [ ] Shuffled order passes locally before merging

## Common pitfalls

- A `vi.mock` path that differs from the import path in the source, so the real module loads.
- `toEqual` ignores properties set to `undefined`; use `toStrictEqual` when that difference matters.
- Leaving `it.only` or `describe.only` in a commit. Enable a lint rule that flags focused tests.
- Coverage used as a goal. Coverage shows what ran, not what was checked; look at the assertions.
- Shared module-level state (a cache, a singleton) that a previous test populated.
