---
name: secrets-hygiene
description: >
  Handle secrets safely: keep credentials out of code, logs, images and CI output; choose between environment
  variables and secret stores; rotate and revoke; scan repositories with gitleaks-style tools; respond to a
  leak; configure .gitignore; and grant least-privilege tokens. Use when the user asks where to put an API key,
  how to rotate a token, what to do after a password was committed, how to scan a repository for secrets,
  or how to pass credentials to a container or CI job.
---

# Secrets hygiene

## Purpose

Keep credentials (API keys, tokens, passwords, private keys, connection strings) confined to the places that need them, for the shortest time possible, with the narrowest rights. Most leaks are ordinary mistakes: a key pasted into a file, a log line that prints a header, a debug image that contains an environment dump. This skill gives the habits and the response plan.

## When to use

- Deciding where a new credential should live and how the application reads it.
- A secret was committed, logged, pasted into a chat or ticket, or baked into an image.
- Setting up secret scanning, pre-commit checks or CI credential handling.
- Rotating credentials on a schedule or after a staff or vendor change.

## Core principles

1. **A secret is a value that grants access.** Usernames, public keys and public identifiers are not secrets. Anything that authenticates is.
2. **Keep secrets out of the artifact.** Source code, images, logs, test fixtures, screenshots and error messages must not contain them. Inject at run time.
3. **Prefer short-lived and scoped credentials** over long-lived, broad ones. Use federated identity (OIDC) where the platform supports it.
4. **Assume any exposed secret is compromised**, even after deletion. Revoke first, then clean up.
5. **Make the safe path the easy path**: a template for the env file, a loader that fails fast when a variable is missing, a scanner in pre-commit and CI.

## Workflow

### Storing and reading a secret

1. Decide the owner and scope: which system issues it, what it can do, who may read it.
2. Store it in the platform's secret store (CI secrets, the cloud secret manager, the orchestrator's secret object) rather than in a file in the repository.
3. In local development, use a git-ignored env file. Commit a template such as `.env.example` with empty values and comments, never real values.
4. Read it at start-up. Fail with a clear message that names the variable but never prints its value.

```bash
# .gitignore additions (adapt to the stack)
.env
.env.*
!.env.example
*.pem
*.key
*.p12
secrets/
```

```python
import os

def required(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise SystemExit(f"missing environment variable: {name}")  # name only, never the value
    return value

DATABASE_URL = required("DATABASE_URL")
```

### Scanning

1. Run a scanner over the working tree and the full history before the first push of a repository: gitleaks, trufflehog or the platform's secret scanning. Check each tool's current documentation for flags.
2. Add a pre-commit hook and the same scan in CI, so the check runs for every push and pull request.
3. Triage results: a true positive goes to the response plan below; a false positive gets an allow-list entry with a reason, scoped to the exact path or pattern, not a blanket ignore.
4. Also scan container images and build logs when they are published, since secrets appear there without touching the source tree.

### After a leak

1. **Revoke or rotate the credential now.** This is the only step that actually closes the exposure. Do it before cleaning history.
2. Check the provider's audit log for use since the exposure time. Note any unexpected access.
3. Remove the value from the current tree, then from history if the repository is private and the team agrees: `git filter-repo` (or the maintained equivalent) and a forced update of every clone and fork. Rewriting history does not undo a copy that was already cloned or cached.
4. Remove copies in logs, tickets, chat, artifacts and caches where you can reach them.
5. Find out how it happened and add the guard that would have caught it (a scanner rule, a log filter, a restricted token).
6. Record the incident: what, when, who was affected, what was revoked, what changed.

### Rotation

- Rotate on a schedule that matches the risk, and immediately on personnel changes, vendor incidents or suspected exposure.
- Support two valid credentials during the change window so the application can switch without an outage; then revoke the old one.
- Automate rotation where the provider offers an API; otherwise keep a checklist with an owner.

## Least-privilege tokens

- Create one token per purpose and per environment. Do not reuse a personal access token in automation.
- Limit scope to the repositories, paths and actions required. Set an expiry.
- In CI, use the workflow's own short-lived token with the minimum permissions, and prefer OIDC to stored cloud keys.
- Remove tokens of people who leave, and review the list quarterly.

## Checklist

- [ ] No secret in source, tests, fixtures, docs, screenshots or image layers.
- [ ] Env files and key files are git-ignored; only templates are committed.
- [ ] Application fails fast on a missing secret without printing it.
- [ ] Logs, error pages and debug output redact headers, query strings and request bodies that carry credentials.
- [ ] Secret scanning runs in pre-commit and CI, and on published images.
- [ ] Each credential has an owner, a scope, an expiry or rotation date.
- [ ] A revocation runbook exists and has been tested on a non-production key.
- [ ] CI jobs print no secret, and do not pass one as a command-line argument (it appears in process lists and in logs).

## Common pitfalls

- Believing that deleting a commit removes the secret. Forks, clones, caches and CI logs keep copies.
- Putting secrets in `ARG` or `ENV` in a Dockerfile, which stays in the image metadata.
- Logging a full request object or a connection string at debug level.
- Using `echo $TOKEN` in a CI step to "check" it.
- Committing a `.env` file and then adding it to `.gitignore`; the file stays in history.
- Shared team passwords in a document instead of a password manager with individual access.
- Long-lived cloud keys in CI when federated identity was available.

## Notes

Scanner rule sets, platform secret features and provider token formats change over time. Check current documentation before relying on a specific rule or option.
