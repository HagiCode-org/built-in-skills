---
name: security-review
description: >
  Review code or a change for security weaknesses with a threat-informed checklist: input validation,
  authentication and authorization, injection, SSRF, unsafe deserialization, secrets, crypto misuse,
  dependency risk, sensitive logging, and file and path handling, with severity ratings and fix guidance.
  Use when the user asks for a security review, a vulnerability check of a diff or module, a pre-release
  security pass, or how to report a finding. Triggers on security review, vulnerability, OWASP, injection, IDOR, XSS.
---

# Security review

## Purpose

Find the weaknesses that an attacker could actually use against this code, explain each one with evidence, rate it by impact and likelihood, and give a concrete fix. A review is not a list of generic warnings; every finding needs a location, a path from attacker input to harm, and a way to verify the fix.

## When to use

- A pull request touches authentication, authorization, input parsing, file handling, network calls, serialization, crypto or secrets.
- Before a release, or after an incident in the same area.
- A user asks "is this safe" about a module, endpoint or script.
- Reviewing third-party or generated code before it is run.

## Core principles

1. **Start from the trust boundary.** Identify where untrusted data enters (HTTP, files, environment, message queues, CLI arguments, other services) and where privileged actions happen. Most findings sit on a path between those two.
2. **Prove reachability.** A dangerous function with only trusted input is a hardening note, not a vulnerability. Trace the data flow from source to sink.
3. **Check the negative cases.** Missing checks matter more than wrong checks: an endpoint with no authorization check at all, an error path that returns data, a default configuration that is open.
4. **Rate by impact and likelihood**, not by how alarming the name sounds. State the assumptions.
5. **Do not overreach.** Do not run exploits against systems you do not own or have permission to test. Demonstrate with a local, minimal reproduction.

## Workflow

1. **Scope.** Name the files, endpoints or diff range, and the assets at risk (accounts, data, money, availability, infrastructure).
2. **Map entry points and sinks.** Use `rg` to find routes, handlers, `exec`, `eval`, SQL built from strings, file operations, outbound HTTP, deserializers, and `innerHTML`-style sinks.
3. **Walk the checklist below** for each entry point. Record each candidate with its file and line.
4. **Confirm each candidate** by reading the surrounding code, including middleware, framework defaults and configuration. Many frameworks escape output or check authorization in a layer the handler does not show.
5. **Rate** each confirmed finding using the scale below.
6. **Write findings** in the format below, ordered by severity. Include a fix and a test or check that proves it.
7. **Report clearly what was not reviewed** and what would need a dynamic test (fuzzing, running the app with a proxy).

## Checklist

- **Input validation**: length, type and range checked at the boundary; allow-lists over block-lists; canonicalization before checks.
- **Authentication**: password storage uses a slow, salted hash function; session tokens are random and invalidated on logout; reset tokens are single-use and expire; rate limiting on login.
- **Authorization**: every object access checks the caller owns or may see that object (watch for IDOR, where the ID comes from the request); role checks happen on the server, not only in the UI.
- **Injection**: parameterized queries; no shell strings built from input (use argument arrays); template rendering with auto-escaping; LDAP, XPath and header injection in string-built requests.
- **XSS and output**: untrusted text escaped for its context; no `dangerouslySetInnerHTML`-style sinks without sanitization; Content-Security-Policy considered.
- **SSRF**: outbound URLs from users are checked against an allow-list of hosts; internal address ranges and redirects are blocked; DNS rebinding considered.
- **Deserialization**: no untrusted input to native object deserializers or `pickle`-style loaders; use schema-validated formats.
- **Files and paths**: resolved paths stay inside the intended directory (canonicalize, then compare prefixes); uploads checked for type and size and stored outside the web root; archive extraction guards against path traversal (`../`) and symlinks.
- **Secrets**: no hard-coded credentials; no secrets in URLs, logs or error messages; comparisons of secrets are constant-time.
- **Crypto**: no home-made algorithms; no MD5 or SHA-1 for security purposes; random values from a cryptographic generator; TLS verification not disabled.
- **Logging**: no passwords, tokens, full card numbers or personal data in logs; errors to users do not reveal stack traces or internal paths.
- **Dependencies**: new packages reviewed for maintenance and known advisories (see the `dependency-audit` skill).
- **Configuration**: debug modes off; CORS not wildcarded with credentials; default admin accounts absent; security headers set.

## Severity scale

| Rating | Meaning | Example |
| --- | --- | --- |
| Critical | Unauthenticated or easy remote compromise, or mass data exposure | Unauthenticated command execution |
| High | Significant data exposure or privilege gain with modest preconditions | Object access without ownership check |
| Medium | Limited impact, or needs an unusual precondition or user action | Reflected XSS needing a click |
| Low | Hardening or defence in depth with no direct path to harm | Verbose error text in a dev-only path |
| Informational | Observation, no exploitable path | Deprecated but safe function |

## Finding format

```markdown
### [High] Object access without ownership check in GET /invoices/{id}
- Location: src/api/invoices.ts:42
- Evidence: the handler loads the invoice by `req.params.id` and returns it; no comparison with `req.user.id`.
- Impact: any signed-in user can read any customer's invoice by changing the ID.
- Fix: load with `where: { id, ownerId: req.user.id }`, return 404 when absent (no 403, to avoid ID probing).
- Verify: add a test where user B requests user A's invoice and receives 404.
```

## Common pitfalls

- Reporting every use of a dangerous function without checking whether input can reach it.
- Trusting the front end to enforce a rule the back end does not enforce.
- Treating a framework's default as always safe without checking the version or the configuration.
- Recommending a fix that moves the check to a different layer that is bypassed by another route.
- Forgetting background jobs, webhooks, admin tools and CLI paths that skip the normal middleware.
- Writing findings without a fix or without a way to verify it.

## Notes

OWASP publishes a Top 10 and Application Security Verification Standard; check the current edition when citing them, since the lists are revised over time.
