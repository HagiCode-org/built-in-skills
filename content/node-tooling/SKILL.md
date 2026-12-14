---
name: node-tooling
description: >
  Set up and maintain Node.js project tooling and hygiene: package.json fields, exports map, scripts, lockfiles and package managers,
  ESLint and formatting, bundlers versus tsc, environment variables, process signals and graceful shutdown, and dependency choice.
  Use when creating or cleaning up a Node project, choosing a package manager, wiring scripts or CI, or handling SIGTERM and env files.
  Triggers: package.json, exports map, lockfile, pnpm, npm ci, eslint config, prettier, biome, env file, SIGTERM, graceful shutdown.
---

# Node.js Tooling and Project Hygiene

Keep a Node project reproducible, small in surface, and predictable to run, lint and ship.

## When to use

- Creating a new Node or TypeScript project, or cleaning up an inherited one.
- Choosing a package manager, adding a lockfile policy or a CI install step.
- Writing the `exports`, `files` or `scripts` fields.
- Adding linting, formatting or a build step.
- Reading environment variables, or writing a long-running process that must stop cleanly.

## Core principles

- One package manager and one lockfile per project. Commit the lockfile; install with the frozen variant in CI.
- Declare what runs. Scripts in package.json are the project's interface; CI and humans call the same names.
- Node version and package manager versions are part of the project. Pin them (`engines`, `packageManager`, `.nvmrc` or equivalent) and check the docs for the versions you use.
- Prefer built-ins (`node:fs/promises`, global `fetch`, `node:test`, `structuredClone`, `AbortController`) before adding a dependency.

## package.json baseline

```json
{
  "name": "@scope/tool",
  "version": "0.1.0",
  "type": "module",
  "private": true,
  "packageManager": "pnpm@<exact version you use>",
  "engines": { "node": ">=20" },
  "scripts": {
    "build": "tsc -p tsconfig.build.json",
    "typecheck": "tsc --noEmit",
    "lint": "eslint .",
    "format:check": "prettier --check .",
    "test": "vitest run"
  }
}
```

Set `engines.node` to the oldest Node line you actually test. Replace the `packageManager` placeholder with the exact version you installed; Corepack reads that field, so check whether your Node release bundles Corepack.

## Exports map

```json
{
  "exports": {
    ".": {
      "types": "./dist/index.d.ts",
      "import": "./dist/index.js"
    },
    "./package.json": "./package.json"
  },
  "files": ["dist"]
}
```

- Put `types` before `import` and `require`; conditions are matched in order.
- `exports` makes everything not listed unimportable, which is the point. Do not add a catch-all subpath unless you mean it.
- Use `"private": true` on apps so they cannot be published by accident.

## Lockfiles and package managers

- Pick one of npm (`package-lock.json`), pnpm (`pnpm-lock.yaml`) or Yarn (`yarn.lock`). Delete the others.
- CI installs: `npm ci`, `pnpm install --frozen-lockfile`, or `yarn install --immutable` for Yarn Berry.
- Upgrade dependencies in a dedicated change. Let Renovate or Dependabot open them, and read the changelogs of major versions.
- Run `npm audit` or the equivalent in CI, and treat findings as a triage task, not an automatic failure, unless policy says otherwise.

## Environment variables

- Commit `.env.example` with names and comments. Never commit `.env`.
- Node can load a file natively: `node --env-file=.env dist/main.js`. The `process.loadEnvFile()` API exists in recent releases; check your version.
- Validate once at startup and fail fast:

```ts
import { z } from "zod";

const Env = z.object({
  PORT: z.coerce.number().int().default(3000),
  DATABASE_URL: z.string().url(),
});
export const env = Env.parse(process.env);
```

## Signals and graceful shutdown

```ts
const controller = new AbortController();

for (const signal of ["SIGINT", "SIGTERM"] as const) {
  process.once(signal, () => {
    controller.abort();
  });
}

await runServer({ signal: controller.signal }); // the server closes on abort
process.exitCode = 0;
```

- Prefer `process.exitCode` over `process.exit()`, so pending output is flushed.
- Give shutdown a deadline, then force exit with a non-zero code.
- Log and exit on `unhandledRejection` and `uncaughtException`; do not keep running in an unknown state.

## Linting and formatting

- Use one formatter (Prettier or Biome) and run it in CI with a check mode.
- Use ESLint flat config (`eslint.config.js` or `.ts`). For TypeScript, use `typescript-eslint`.
- Keep rules that catch bugs (floating promises, unused variables, unsafe `any`) and drop style debates to the formatter.

## Build tool or tsc

- Library: `tsc` emitting `.js` and `.d.ts` mirrors the source and is easy to debug. A bundler is optional.
- Application or browser code: a bundler (Vite, esbuild, Rollup) handles assets and produces the bundle.
- Either way, run `tsc --noEmit` for type checking, because many bundlers only transpile.
- Node's built-in TypeScript type stripping runs files without a build step, but it does not type check, and some syntax (enums, namespaces) needs transform support. Confirm the flag and support for your Node version.

## Dependency choice

Before adding a package, check:

- Does the platform already provide it?
- Is it maintained, with a recent release and an issue tracker that responds?
- Does it support ESM, your Node range, and your license policy?
- How large is its install and runtime footprint?

## Checklist

- [ ] One lockfile, committed; CI uses the frozen install
- [ ] `engines` and package manager version pinned
- [ ] `exports`, `files` and `private` set deliberately
- [ ] `.env` ignored, `.env.example` present, env validated at startup
- [ ] SIGINT and SIGTERM handled with a shutdown deadline

## Common pitfalls

- Running `npm install` in CI, which rewrites the lockfile silently.
- Missing `types` in the exports map, so consumers get no declarations.
- Using `process.exit()` in the middle of writes, which truncates output.
- Listing a dependency in `devDependencies` that the published code imports at runtime.
- Mixing `"type": "module"` with CommonJS config files that still use `require`. Rename them to `.cjs` or convert.
