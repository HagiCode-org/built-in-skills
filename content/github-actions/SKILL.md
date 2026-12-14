---
name: github-actions
description: >
  Write, review and debug GitHub Actions workflows: triggers, least-privilege permissions, pinning actions
  to commit SHAs, caching, matrix builds, reusable workflows, OIDC instead of long-lived secrets,
  concurrency, artifacts and the pull_request_target trap. Use when the user asks to add or change a
  workflow, secure a CI pipeline, speed up a slow job, or explain why a run failed or a token lacks permission.
---

# GitHub Actions

## Purpose

Keep CI and automation workflows correct, fast and safe. A workflow runs code with a token and sometimes with secrets, so each choice of trigger, permission and action version is a security decision as well as a build decision.

## When to use

- Creating a new workflow for build, test, lint, release or scheduled jobs.
- Reviewing a workflow for permissions, untrusted input or unpinned actions.
- Speeding up a slow pipeline with caching, parallelism or path filters.
- A run fails in a way that is not obvious from the first error line.

## Core principles

1. **Least privilege by default.** Set `permissions:` at the top of each workflow to `contents: read`, then grant more per job only when needed.
2. **Pin third-party actions to a full commit SHA**, with the version in a trailing comment. Tags can be moved; SHAs cannot. Keep pins current with an update tool.
3. **Treat every event field as untrusted input** when it comes from issues, pull requests, comments, branch names or commit messages. Pass it through an environment variable, never interpolate it into a `run:` script.
4. **Avoid long-lived cloud credentials.** Use OIDC (`id-token: write`) to obtain short-lived credentials from the cloud provider.
5. **Make runs idempotent and cancellable.** Use `concurrency` so a newer push replaces an older one on the same branch.

## Workflow

1. Decide the trigger: `push` and `pull_request` for checks, `workflow_dispatch` for manual runs, `schedule` for periodic jobs, `workflow_call` for reusable ones. Limit branches and paths where safe.
2. Write the top-level `permissions:` and `concurrency:` blocks before any job.
3. Give each job the smallest runner and the shortest steps. Use built-in cache options of setup actions where they exist, otherwise `actions/cache` keyed on the lockfile hash.
4. Validate syntax locally with a linter such as `actionlint` (check its current install method), and test shell steps with `shellcheck`.
5. Push to a branch and watch: `gh run watch` or `gh run list --branch <branch>`.
6. On failure: `gh run view <id> --log-failed`, then `gh run rerun <id> --failed` once the cause is fixed. Use `ACTIONS_STEP_DEBUG=true` as a repository secret or variable only while debugging, and remove it afterwards.

```yaml
name: ci
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}
jobs:
  test:
    runs-on: ubuntu-24.04
    timeout-minutes: 20
    strategy:
      fail-fast: false
      matrix:
        node: [20, 22]
    steps:
      - uses: actions/checkout@<full-commit-sha>  # v4.x
        with:
          persist-credentials: false
      - uses: actions/setup-node@<full-commit-sha>  # v4.x
        with:
          node-version: ${{ matrix.node }}
          cache: npm
      - run: npm ci
      - run: npm test
        env:
          PR_TITLE: ${{ github.event.pull_request.title }}   # untrusted: never inline in run
```

```yaml
# OIDC: no stored cloud key. The job asks for a short-lived token.
permissions:
  contents: read
  id-token: write
steps:
  - uses: <cloud-login-action>@<full-commit-sha>
    with:
      role-to-assume: <role-arn-from-variable>
```

## Security checklist

- [ ] Top-level `permissions` is set; no `write-all` and no default write token left in place.
- [ ] Every third-party `uses:` is pinned to a SHA. First-party `actions/*` pins are also SHAs in security-sensitive workflows.
- [ ] `pull_request_target` is not used with a checkout of the pull request head, and it never runs untrusted code with secrets. If it is needed for labelling or comments, it only reads metadata.
- [ ] No `${{ github.event.* }}` or `${{ inputs.* }}` expressions inside `run:` scripts; they go through `env:`.
- [ ] `persist-credentials: false` on checkout unless a later step needs to push.
- [ ] Secrets are passed only to the steps that need them, not set at workflow level.
- [ ] Self-hosted runners are not used for workflows that run on public pull requests from strangers.
- [ ] Third-party actions and reusable workflows come from sources you trust; read their code before pinning.

## Reusable workflows and matrix

- Put shared jobs in a file with `on: workflow_call` and declare `inputs` and `secrets` explicitly. Callers pass `secrets: inherit` only when the callee is trusted.
- Use `needs` to order jobs and `if: always()` only when a later job must run after a failure.
- Keep matrices small; a 3x3 matrix multiplies cost and queue time. Use `include` for one-off combinations.

## Artifacts and releases

- `actions/upload-artifact` with an explicit `retention-days` and a name that includes the matrix value.
- Pass files between jobs through artifacts, not through the shared cache, which is not guaranteed to persist.
- For release jobs, separate build (no write permission) from publish (write permission, protected environment with required reviewers).

## Common pitfalls

- `on: pull_request` from a fork has a read-only token and no secrets. A workflow that needs secrets for forks has a design problem, not a permission problem to fix by loosening.
- Cache keys without the lockfile hash, so the cache never changes or always misses.
- `continue-on-error: true` on a required check, which turns failures into green checks.
- `if: github.event_name == 'push'` conditions that silently skip a job someone expected to run.
- Relying on `set -e` in multi-line `run:` steps. Set `shell: bash` and use `set -euo pipefail` explicitly when needed.
- Timeouts missing, so a hung job runs for hours.
- Reading secrets with `echo`. Masking is best-effort; never print them, even base64 encoded.

## Notes

Runner images, action major versions, the `GITHUB_TOKEN` default permissions setting and the list of available events change over time. Check the current GitHub Actions documentation for syntax you have not used recently.
