---
name: dependency-audit
description: >
  Audit third-party dependencies: build an inventory and SBOM, run vulnerability scanners per ecosystem,
  check license compatibility, spot abandoned packages and typosquatting, pin versions with lockfiles, set an
  update policy and report findings. Use when the user asks to check packages for vulnerabilities, produce an
  SBOM, review licenses, decide whether to add a dependency, plan upgrades, or assess supply-chain risk.
---

# Dependency audit

## Purpose

Know exactly which third-party code a project ships or runs, which of it has known problems, whether its license allows the intended use, and how it will be kept current. An audit produces an inventory, a list of actionable findings with owners, and a policy that stops the same problems returning.

## When to use

- Before a release, or on a regular schedule, to check for known vulnerabilities.
- Adding a significant dependency, or a new ecosystem to a project.
- A customer or regulator asks for an SBOM or a license list.
- A scanner or advisory names a package the project uses.
- Judging whether a dependency is safe to keep, replace or remove.

## Core principles

1. **Inventory first.** You cannot assess what you have not listed. Include transitive dependencies, container base images and build tools, not only the direct manifest entries.
2. **Lockfiles are the source of truth.** Scan what is actually resolved, and commit the lockfile for applications so builds are repeatable.
3. **Reachability matters but does not excuse.** A vulnerable function that the code never calls is lower priority, not zero; confirm with the advisory text before dismissing it.
4. **Prefer fewer, well-maintained dependencies.** Each dependency is code you run and must update.
5. **Supply chain is part of the audit.** Check who publishes a package, how recently it changed, and whether the name is a near-copy of a popular one.

## Workflow

1. **Generate the inventory** for each ecosystem using its own tool (see the table). Keep the output in a build artifact, not in a hand-written list.
2. **Produce an SBOM** in a standard format (CycloneDX or SPDX) if one is required. Generator tools change; check their current documentation.
3. **Scan for vulnerabilities** with the ecosystem tool and a cross-ecosystem scanner that reads lockfiles (for example OSV-based tools). Compare results; a single source misses items.
4. **Triage each finding**: severity, whether the vulnerable path is reachable, whether a fixed version exists, and the cost of upgrading.
5. **Check licenses** against the project's policy: permissive licenses usually fine, copyleft needs review for distribution, unknown or missing licenses block until resolved.
6. **Check health**: last release date, maintainer count, deprecation notices, open critical issues.
7. **Check supply-chain signals**: publisher identity, install scripts, unexpected new maintainers, names one edit away from a popular package.
8. **Write the report** (format below) and open tracked work for each action.

| Ecosystem | Inventory and resolved versions | Vulnerability check |
| --- | --- | --- |
| npm, pnpm, yarn | lockfile plus `npm ls --all` or the package manager's list command | `npm audit`, `pnpm audit`, or an OSV scanner |
| Python | `pip freeze` or the lock tool's export | `pip-audit` |
| Rust | `Cargo.lock`, `cargo tree` | `cargo audit`, `cargo deny` for licenses and sources |
| Go | `go.sum`, `go list -m all` | `govulncheck` |
| .NET | `dotnet list package --include-transitive` | `dotnet list package --vulnerable --include-transitive` |
| Containers | image digest and OS package list | an image scanner against the built image |

Command names and flags change; confirm them in each tool's current documentation before writing them into a script.

## Pinning and lockfiles

- Applications: commit the lockfile and install with the frozen or clean variant in CI (for example `npm ci`, `pip install --require-hashes` when generated with hashes, `cargo build --locked`).
- Libraries: commit the lockfile for development and test, but publish ranges that consumers can satisfy.
- Pin container base images to a specific tag or digest and rebuild on a schedule to pick up patches.
- Use version ranges only with a lockfile that records the exact resolution.

## Update policy (example to adapt)

- Security fixes with a known exploit path: apply within days, with a hotfix branch if needed.
- Other security advisories: apply in the next regular update window.
- Routine updates: a scheduled dependency pull request (for example weekly or monthly), grouped by ecosystem, with the test suite as the gate.
- Major version upgrades: one at a time, with the changelog read and a dedicated branch.
- Abandoned packages: set a review date; replace or fork when the risk is material.

## Report format

```markdown
## Dependency audit: <project>, <date>

Scope: <manifests and lockfiles, images, build tools>
Tools and versions: <names, versions, database date>

| Severity | Package | Version | Advisory | Reachable | Fix | Owner | Action |
| --- | --- | --- | --- | --- | --- | --- | --- |
| High | example-lib | 2.1.0 | <id> | Yes, parser path | 2.1.4 | team-a | upgrade this sprint |

Licenses needing decision: <list>
Abandoned or risky packages: <list>
Not checked: <items and why>
```

## Checklist

- [ ] Inventory generated from lockfiles, including transitive and build dependencies.
- [ ] At least two vulnerability sources compared for each ecosystem.
- [ ] Every high or critical finding has a reachability note and an owner.
- [ ] License policy applied; unknown licenses resolved or blocked.
- [ ] New dependencies checked for maintenance, publisher and name similarity.
- [ ] Install scripts of new packages reviewed.
- [ ] Lockfiles committed and installed with frozen or locked flags in CI.
- [ ] Next audit date and update window recorded.

## Common pitfalls

- Scanning only the top-level manifest and missing the transitive tree where most findings live.
- Dismissing a finding because "we do not use that function" without checking the advisory's actual trigger.
- Updating everything at once, so a failure cannot be traced to one change.
- Typosquatting: installing a name that differs by one letter or a separator from the intended package.
- Copying code from a package into the project, which removes it from every scanner and from the license record.
- Treating a clean scan as proof of safety; scanners only know published advisories.
- Using a `latest` tag for a base image or an unpinned action version in CI.
