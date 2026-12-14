---
name: threat-modeling
description: >
  Run a lightweight threat model for a system or a feature: decompose it, draw data-flow diagrams with
  trust boundaries, apply STRIDE per element, define assets and abuse cases, choose mitigations and record
  residual risk. Use when the user asks for a threat model, a design security review before building a
  feature, a STRIDE analysis, a trust boundary diagram, or what could go wrong with a new integration.
---

# Threat modeling

## Purpose

Find security problems while the design is still cheap to change. A threat model answers four questions: what are we building, what can go wrong, what do we do about it, and did we check that we did. It is a structured conversation that produces a short document and a list of decisions, not a long report.

## When to use

- A new feature handles sensitive data, money, identity, or a new external integration.
- A change moves a trust boundary: a new public endpoint, a new tenant, a plug-in or script runner, a mobile client, an agent that acts on a user's behalf.
- Before a design review where someone asks "how could this be abused".
- After an incident, to find the same class of problem elsewhere.

## Core principles

1. **Model what exists, then what changes.** Diagram the current system, mark the change, and focus on the new or altered paths.
2. **Trust boundaries are where threats live.** Every arrow that crosses from less trusted to more trusted code or data is a place to check.
3. **Think like the attacker and the careless insider.** Include misuse by legitimate users, misconfiguration and supply-chain risk, not only outside attackers.
4. **Keep it proportionate.** A one-page model for a small feature beats a forty-page model nobody reads. Expand only where the assets are valuable.
5. **Every threat gets a disposition**: mitigate, accept (with an owner), transfer, or avoid. "Accept" without a name is not allowed.

## Workflow

1. **Describe the system** in a few sentences: purpose, users, main components, external services, and what data flows where.
2. **List assets**: data (personal, credentials, financial, content), capabilities (ability to act as a user, admin rights, compute, money), and availability requirements.
3. **Draw a data-flow diagram (DFD)**: external entities (rectangles), processes (circles), data stores (parallel lines), data flows (arrows), and trust boundaries (dashed boxes). Use the text sketch below if no diagram tool is available.
4. **Apply STRIDE** to each process, data store and flow that crosses a boundary (table below).
5. **Write abuse cases**: "As a user with a free account, I try to read another tenant's report by changing an ID."
6. **Choose mitigations** and mark each as present, planned or missing. Prefer controls that remove the threat (no stored secret, no public endpoint) over controls that detect it.
7. **Record residual risk** and who accepted it, with a date.
8. **Turn open items into work**: tickets or tests, each linked to the threat it addresses.

```text
[Browser user] --HTTPS--> | TB1 | [Web API] --SQL--> [(Database)]
                                   |
                                   +--HTTPS--> [Payment provider]   (TB2: external)
[Admin tool] ------------> | TB1 | [Web API]   (admin role check here)
```

## STRIDE per element

| Threat | Question to ask | Typical mitigation |
| --- | --- | --- |
| Spoofing | Can someone pretend to be another user, service or system? | Strong authentication, signed tokens, mutual TLS for services |
| Tampering | Can data be changed in transit or at rest without detection? | Integrity checks, signatures, authorization on writes, least-privilege storage |
| Repudiation | Can an actor deny an action that mattered? | Audit logs with identity and time, protected from edit |
| Information disclosure | Can data leak to someone who should not see it? | Encryption, access control, minimal responses, safe error messages |
| Denial of service | Can the feature be made to fail or become too slow or costly? | Rate limits, quotas, timeouts, payload size limits, backpressure |
| Elevation of privilege | Can a low-privilege actor do a high-privilege thing? | Server-side authorization per object and action, minimal roles, sandboxing |

Apply the table to each flow that crosses a trust boundary first; then to stores; then to processes.

## Abuse cases and mitigations

- Write at least one abuse case per asset.
- For each, name the control that stops it and the test that proves the control works.
- Watch for controls that exist only in the user interface, controls that depend on client-supplied values, and controls that a background job or import path bypasses.

## Residual risk record

```markdown
| Threat | Disposition | Control | Residual risk | Owner | Review date |
| --- | --- | --- | --- | --- | --- |
| Cross-tenant report read via ID change | Mitigate | Owner check in query | Low | feature owner | next release |
| Webhook replay | Mitigate | Signature and timestamp window | Low | integration owner | next release |
| Provider outage | Accept | Retry with backoff, degraded mode | Medium | product owner | quarterly |
```

## Checklist for a feature review

- [ ] Assets and their owners are listed.
- [ ] Every new trust boundary crossing is on the diagram.
- [ ] STRIDE was applied to each crossing flow and each new store.
- [ ] Each threat has a disposition; each "accept" has a named owner.
- [ ] Authentication and authorization are specified for each new endpoint or action.
- [ ] Data classification is set for each new field (what is personal or secret).
- [ ] Logging captures the security-relevant events without logging the sensitive data.
- [ ] Abuse and rate limits are stated for public or costly operations.
- [ ] Third-party components and their permissions are listed.
- [ ] The model is dated and stored next to the design, and revisited when the design changes.

## Common pitfalls

- Modelling only the happy path, so the admin or import route is missing.
- Listing threats without mitigations, which produces a document with no decisions.
- Treating a tool's default configuration as the design.
- Assuming the internal network is trusted after a change that exposes it.
- Forgetting the people in the loop: support staff, contractors, and users who share accounts.
- Declaring the model complete once and never updating it after the design changes.

## Notes

Method names such as STRIDE and DFD notation are long established; tooling for drawing models changes. Use whatever diagram format the team already reads.
