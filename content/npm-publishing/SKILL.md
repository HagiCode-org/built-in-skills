---
name: npm-publishing
description: >
  Publish an npm package safely: package.json exports, types, files and sideEffects, semver decisions, provenance and trusted
  publishing from CI, pre-release versions and dist-tags, dry-run and tarball verification, and deprecation. Use when preparing a
  first release, cutting a version, setting up a publish workflow, or checking what a package ships. Triggers: npm publish,
  trusted publishing, provenance, OIDC, dist-tag, prerelease, npm pack, publint, deprecate, semver, exports types.
---

# npm Publishing

Ship a package whose contents, types and version number are exactly what the release intended, with a traceable build.

## When to use

- Preparing the first publish of a package, or a new scope.
- Cutting a stable, pre-release or patch version.
- Writing or reviewing a GitHub Actions publish workflow.
- Checking that a tarball contains only the intended files and resolves in ESM and CJS consumers.
- Deprecating a broken version.

## Core principles

- Publish from CI, not a laptop. Use trusted publishing (OIDC) so no long-lived npm token exists.
- Verify the tarball before publishing. What you test should be what you ship.
- Versions are a contract. Breaking changes need a major bump; new exports need a minor.
- Check the npm CLI and registry docs for your version. Trusted publishing and provenance rules have changed; confirm the minimum CLI version and settings in the current docs.

## package.json for a publishable library

```json
{
  "name": "@scope/parser",
  "version": "1.4.0",
  "description": "Parse example documents",
  "license": "MIT",
  "type": "module",
  "sideEffects": false,
  "files": ["dist"],
  "exports": {
    ".": {
      "types": "./dist/index.d.ts",
      "import": "./dist/index.js"
    },
    "./package.json": "./package.json"
  },
  "repository": { "type": "git", "url": "git+https://github.com/owner/parser.git" },
  "engines": { "node": ">=20" },
  "publishConfig": { "access": "public" }
}
```

- `files` is an allowlist. Anything not listed is excluded; check `.npmignore` does not override it unexpectedly.
- Scoped packages are private by default. `publishConfig.access: "public"` is needed for a public scoped package.
- Set `sideEffects: false` only when the modules truly have no import-time side effects, or the bundler may drop needed code.
- Keep source maps from shipping secrets; do not include `sourcesContent` of private files.

## Publish workflow with trusted publishing

Configure a trusted publisher for the package on npmjs.com (repository owner, repository name, workflow file, optional environment). Then:

```yaml
name: publish
on:
  push:
    tags: ["v*"]
permissions:
  contents: read
  id-token: write
jobs:
  publish:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 22
      - run: npm ci
      - run: npm test && npm run build
      - run: npm publish --provenance --access public
```

- `id-token: write` lets the job prove its identity to npm, which replaces the token.
- `--provenance` attaches a signed statement linking the tarball to the source commit. Provenance requires a public source repository.
- Check whether `actions/setup-node` with `registry-url` writes a token placeholder that conflicts with OIDC in your versions; the current docs describe the working combination.
- Protect the release with a GitHub environment and required reviewers if the package is important.

## Verify before publishing

```bash
npm run build
npm pack --dry-run                       # list exactly what would ship
npm pack                                 # create the tarball locally
npx publint                              # checks exports and package metadata
npx @arethetypeswrong/cli --pack .       # checks types resolve for ESM and CJS consumers
npm publish --dry-run --access public    # final gate, no upload
```

Inspect the list. A missing `dist/` is a build problem; a `test/` or `.env` in the list is a `files` problem.

## Semver decisions

- Patch: fixes with the same API and behaviour.
- Minor: new exports, new optional parameters, new behaviour that old callers do not see.
- Major: removed or renamed exports, changed return types, dropped Node versions, changed defaults that alter output.
- Changing `exports` paths or the `types` target is breaking for consumers that import deep paths.

## Pre-releases and dist-tags

```bash
npm version 2.0.0-beta.0 --no-git-tag-version
npm publish --tag next --access public
npm dist-tag add @scope/parser@1.4.0 latest   # promote a version
npm view @scope/parser dist-tags
```

- A pre-release published with `--tag next` leaves `latest` on the last stable version, so `npm install` stays safe.
- Use `beta`, `rc` or `next` consistently, and state the tag in the release notes.

## Deprecation and unpublish

- Prefer `npm deprecate` over unpublish. Unpublish has registry-wide consequences and time limits, and breaks everyone who pinned the version.
- Example: `npm deprecate "@scope/parser@1.2.0" "Security fix in 1.2.1; upgrade"`.
- Deprecate a range only when the whole range is affected.

## Checklist

- [ ] Publishing is done from CI with trusted publishing and `id-token: write`
- [ ] `files`, `exports` and `types` checked with `npm pack --dry-run` and `publint`
- [ ] Version bump matches the semver change
- [ ] Pre-release goes to a non-`latest` tag
- [ ] Tests and build run before publish in the same job
- [ ] Two-factor authentication is enabled on the npm account and the organization

## Common pitfalls

- Publishing a stale `dist/` because the build step was skipped or failed silently.
- `prepare` runs on git installs and can rebuild or fail for consumers; use `prepack` or `prepublishOnly` for build-on-publish.
- Forgetting `types` in the exports map, so TypeScript users see `any`.
- Shipping test fixtures or secrets that the `files` list did not exclude.
- Re-using a version number after a failed publish. Versions cannot be overwritten; bump and publish again.
- Breaking ESM-only consumers by dropping a CJS entry without a major bump.
