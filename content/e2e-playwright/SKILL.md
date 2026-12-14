---
name: e2e-playwright
description: >
  Write, run and debug end-to-end browser tests with Playwright: role-based locators,
  auto-waiting assertions, fixtures, saved auth state, network mocking, traces and CI setup.
  Use when the user asks for Playwright tests, an e2e or browser test suite, a flaky UI test,
  a failing CI browser job, a trace viewer question, or how to log in once and reuse the session.
---

# End-to-end testing with Playwright

## Purpose

Verify a web application the way a user reaches it: through the browser, the real router, and the real backend (or a controlled stand-in). Playwright drives Chromium, Firefox and WebKit from one API. This skill covers how to write stable tests, keep them fast, and diagnose the failures they report.

## When to use

- Adding or repairing a browser test for a user journey (sign-up, checkout, settings change).
- A test passes locally and fails in CI, or passes on retry only (flaky).
- Setting up Playwright in a repository, including CI and reports.
- Deciding whether a behaviour belongs in an e2e test at all (see the `test-strategy` skill).

## Core principles

1. **Test user-visible behaviour.** Prefer locators that match what a user perceives: `getByRole`, `getByLabel`, `getByText`, then `getByTestId` as a last resort. Avoid CSS chains that depend on layout.
2. **Never sleep.** Replace `waitForTimeout` with web-first assertions (`expect(locator).toBeVisible()`), which retry until a timeout. Wait for a condition, not for a duration.
3. **Each test is independent.** It creates its own data, does not depend on test order, and cleans up or uses a fresh database namespace.
4. **Log in once, not per test.** Save authenticated state with a setup project and reuse it through `storageState`.
5. **Mock at the network edge only when the thing under test is not the network.** Use `page.route` to stub third-party calls, rate limits or rare error states; do not stub the feature you are testing.
6. **Keep failure evidence.** Traces, screenshots and videos on failure are cheaper than reruns.

## Workflow

1. Check the project's current Playwright version and config (`playwright.config.ts`); read the current docs for any API you are unsure of.
2. Install browsers once: `npx playwright install --with-deps` (CI) or `npx playwright install` (local).
3. Start the app from config instead of by hand, using `webServer` with `reuseExistingServer: !process.env.CI`.
4. Write the test around one journey, with one clear assertion goal. Use `test.step` for long flows so the report shows where it failed.
5. Run one test with `--headed` or `--ui`, then the full suite. Run it repeatedly to expose flakiness: `npx playwright test --repeat-each=10 path/to/spec.ts`.
6. On failure, open the trace: `npx playwright show-trace path/to/trace.zip`. Read the action log, network tab and the DOM snapshot at the failing step before changing the test.

```ts
// playwright.config.ts (essentials)
import { defineConfig } from '@playwright/test';

export default defineConfig({
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  fullyParallel: true,
  workers: process.env.CI ? '50%' : undefined,
  use: {
    baseURL: 'http://localhost:3000',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
  },
  projects: [
    { name: 'setup', testMatch: /auth\.setup\.ts/ },
    {
      name: 'chromium',
      use: { browserName: 'chromium', storageState: '.auth/user.json' },
      dependencies: ['setup'],
    },
  ],
});
```

```ts
// tests/auth.setup.ts: log in once and save the state
import { test as setup, expect } from '@playwright/test';

setup('authenticate', async ({ page }) => {
  await page.goto('/login');
  await page.getByLabel('Email').fill(process.env.E2E_USER!);
  await page.getByLabel('Password').fill(process.env.E2E_PASSWORD!);
  await page.getByRole('button', { name: 'Sign in' }).click();
  await expect(page).toHaveURL(/dashboard/);
  await page.context().storageState({ path: '.auth/user.json' });
});
```

```ts
// A stubbed third-party call, while the feature under test stays real
await page.route('**/api.payments.example/**', (route) =>
  route.fulfill({ status: 503, json: { error: 'unavailable' } }),
);
await page.getByRole('button', { name: 'Pay' }).click();
await expect(page.getByRole('alert')).toContainText('Try again later');
```

## Checklists

- [ ] Locators: role, label or text first; no XPath or nth-child unless nothing else exists.
- [ ] No `waitForTimeout`, no fixed sleeps; every wait is an `expect` or a load-state wait tied to a real event.
- [ ] Test data is created per test (unique names, e.g. with a timestamp or random suffix) and removed or isolated.
- [ ] Auth comes from `storageState`, and the state file is git-ignored.
- [ ] `forbidOnly` and bounded `retries` are set for CI.
- [ ] Artifacts (`trace`, `screenshot`, `video`) are uploaded from CI on failure.

## Flake triage

1. Reproduce with `--repeat-each` and `--workers=1` to separate timing from parallel interference.
2. Look for shared state: one database row used by two tests, a cookie leaking between projects, a fixed port.
3. Compare the failing trace with a passing one. A missing network response or an animation still in progress is the usual cause.
4. Fix the cause. Do not raise timeouts or add retries to hide it; a retry that passes is still a flaky test that must be reported.
5. Quarantine a test only with a tracked issue and an owner, using `test.fixme` or a tag, never by deleting it silently.

## CI setup (generic)

- Install dependencies with the lockfile, then browsers with `--with-deps`. Cache the browser download directory keyed on the Playwright version.
- Run `npx playwright test` with `CI=true`. Upload `playwright-report/` and `test-results/` with `if: failure()` and a short retention.
- Shard large suites across jobs with `--shard=1/4` and merge the blob reports.
- Give the job read-only repository permissions; it needs no write token.

## Common pitfalls

- `click()` on an element that is covered by an overlay: the test should wait for the overlay to disappear, not force the click.
- Asserting on text immediately after an action without `expect`, which reads a stale value.
- `page.waitForLoadState('networkidle')` as a general fix. It is discouraged; wait for the specific response or element.
- Storing real credentials in the repository or in test output. Use CI secrets and environment variables.
- Running against production data. Point e2e tests at a disposable environment.
