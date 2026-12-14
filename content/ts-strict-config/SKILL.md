---
name: ts-strict-config
description: >
  Set up or tighten a TypeScript tsconfig.json: strict flags, noUncheckedIndexedAccess, module and moduleResolution choices,
  ESM vs CJS output, project references, paths, declaration output, isolatedModules, and an incremental path to strict mode.
  Use when creating a tsconfig, fixing a compiler option, enabling strict in a legacy codebase, or hitting module resolution errors.
  Triggers: tsconfig, strict mode, noUncheckedIndexedAccess, moduleResolution, NodeNext, project references, composite, paths.
---

# TypeScript Strict Configuration

Produce a tsconfig.json whose flags match how the code really runs, and migrate existing code toward strict mode without a big-bang rewrite.

## When to use

- Creating a new TypeScript package or app, or adding a tsconfig to an existing one.
- Enabling strictness in a legacy codebase.
- Resolving TS2307 ("cannot find module") or extension errors after moving between ESM and CJS.
- Setting up project references, or declaration output for a published library.

## Core principles

- Strict is the target. Loosening a flag needs a written reason in a config comment or the pull request.
- The config must match the runtime. Module settings describe what Node or the bundler actually loads.
- Options depend on the TypeScript version. Run `npx tsc --version` and read the release notes before relying on a flag. Newer majors deprecate older values such as legacy `moduleResolution` modes and `baseUrl`; verify in the docs for your version.
- Type checking and emit are separate jobs. `tsc` can check and emit, but a bundler may emit while `tsc --noEmit` checks.

## Baseline

```jsonc
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "NodeNext",
    "moduleResolution": "NodeNext",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noImplicitOverride": true,
    "noFallthroughCasesInSwitch": true,
    "verbatimModuleSyntax": true,
    "isolatedModules": true,
    "declaration": true,
    "declarationMap": true,
    "outDir": "dist",
    "rootDir": "src",
    "skipLibCheck": true
  },
  "include": ["src"]
}
```

## What the flags do

- `strict` turns on `noImplicitAny`, `strictNullChecks`, `strictFunctionTypes`, `strictBindCallApply`, `strictPropertyInitialization`, `noImplicitThis`, `useUnknownInCatchVariables` and `alwaysStrict`.
- `noUncheckedIndexedAccess` is not part of `strict`. It makes `arr[i]` and `record[key]` typed as `T | undefined`. Enable it for any code that indexes.
- `exactOptionalPropertyTypes` separates `x?: T` from `x?: T | undefined`. Adopt it after `strict` is clean, since it changes many call sites.
- `verbatimModuleSyntax` requires `import type` for type-only imports and keeps other imports as written.
- `isolatedModules` requires each file to be transpilable alone, which esbuild, SWC and Babel need.

## Module choices

- Node ESM package: set `"type": "module"` in package.json, and use `module` and `moduleResolution` of `NodeNext`. Relative imports carry the emitted extension: `import { x } from "./util.js"` even though the source file is `util.ts`.
- Node CJS package: omit `"type"` (or set `"commonjs"`). Under NodeNext, each `.ts` file follows the nearest package.json `type`.
- Bundled app (Vite, webpack, esbuild): `"module": "ESNext"`, `"moduleResolution": "Bundler"`, `"noEmit": true`. Extensionless imports are allowed here.
- Never copy a bundler resolution setting into a Node library. The types pass and the emitted code fails at runtime.

## Project references

- Mark each referenced project `"composite": true`, which also requires `declaration`.
- The root tsconfig uses `"files": []` and `"references": [{ "path": "./packages/core" }]`.
- Build with `tsc -b` for ordered, incremental builds across projects.

## Paths

- For Node packages, prefer the `imports` field in package.json (for example `"#internal/*"`). It works at runtime without a bundler.
- `compilerOptions.paths` only changes type resolution. tsc does not rewrite it on emit, so the runtime or bundler must map the same aliases.

## Incremental migration to strict

1. Turn on `strict` on a branch and count errors per file: `npx tsc --noEmit --pretty false | cut -d'(' -f1 | sort | uniq -c | sort -rn`.
2. If the count is too large, create `tsconfig.strict.json` that extends the base config and lists only clean folders in `include`. Add folders as they turn green.
3. Enable one flag at a time, one pull request per flag.
4. Use `// @ts-expect-error <reason>` rather than `@ts-ignore`. An unused expect-error is itself an error, so stale suppressions get caught.

## Checklist

- [ ] `strict` and `noUncheckedIndexedAccess` are on, or each exception is documented
- [ ] `module` and `moduleResolution` match the runtime that loads the output
- [ ] Relative ESM imports carry extensions
- [ ] `tsc --noEmit` (or `tsc -b`) runs in CI
- [ ] Test files are included by some tsconfig, so they are type-checked too
- [ ] `declaration` output is checked, for example with a package exports check

## Common pitfalls

- Using `skipLibCheck` to hide your own errors. It skips only `.d.ts` checking.
- Enabling `allowJs` and `checkJs` on a large JavaScript codebase and drowning in errors. Migrate in stages.
- An `include` that misses `test/`, so tests are never type-checked.
- Raising `target` without confirming the minimum Node or browser version you support.
- Mixing default imports of CJS modules with `esModuleInterop` settings that differ between packages.
- Declaring `paths` without an equivalent runtime mapping, which passes `tsc` and crashes at import time.
