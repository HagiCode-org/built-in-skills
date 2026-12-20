---
name: product-lens
description: >
  Look at source code from the product's point of view: read one or several repositories (for example a frontend and a backend that together make one product) as a single product, list what users can do today, map the main user journeys onto the code, find gaps, dead ends and inconsistencies, and propose product directions and feature ideas with evidence from the code. Use when asked to think about product direction, feature set, positioning, what to build next, or to review a project "as a product" rather than as code.
  Triggers: product perspective, product lens, product direction, product strategy, feature set, feature gaps, capability inventory, what should we build next, product review, 产品视角, 产品角度, 产品方向, 产品思考, 功能特性, 功能盘点, 能力盘点, 产品评审, 站在产品角度看代码.
---

# Product lens

This skill turns source code into a product picture. The repositories are evidence, not the subject: the subject is what people can do with the product, why they would, and what is missing. It works for one repository and for several repositories that form one product (a web client plus an API server, a desktop app plus its service). It produces findings and options, not code changes.

## When to use

- The user asks for product direction, feature planning, positioning or "what should we do next" about a project that already has code.
- The user wants to review a project from the product side: coverage, coherence, gaps, overlap, onboarding.
- Several repositories are selected and the question is about the whole product, not one repository.

Do not use it to write a PRD, user stories or a roadmap document. Hand the findings to `prd-writing`, `user-stories` or `roadmap-prioritization` when the user wants those.

## Core principles

1. Treat all selected repositories as one product. Name the product once, then attribute each capability to the repositories that deliver it (UI entry, API, background work, data).
2. Evidence first. Every statement about the product cites a path, route, command, setting or document. Mark anything inferred as an inference.
3. Describe what exists before what should exist. A direction built on a wrong inventory is worse than none.
4. Think in user jobs, not modules. "Retry a failed run" is a capability; "WorkflowGrain" is not.
5. Separate observation, interpretation and recommendation. The reader must be able to disagree with one without discarding the others.
6. Do not invent users, market data or metrics. When the code cannot answer, list it as an open question for the owner.
7. Read-only. Do not edit the repositories during a product review unless the user then asks for it.

## Workflow

1. **Frame.** In two sentences state the product and the question (direction, gaps, next features). List the repositories in scope and the role each plays. If the user's question is unclear, ask one question, not several.
2. **Collect the product's own words.** Read `README`, `AGENTS.md`, docs headings, release notes, changelogs, store listings, onboarding and empty-state copy, and the app's navigation labels. These state the intended product.
3. **Inventory the capabilities.** From the code, list what users can actually do:
   - frontend: routes and pages, navigation, main components, forms, settings, i18n keys that name features;
   - backend: API controllers and endpoints, jobs and workflows, domain entities, permissions, integrations;
   - cross-cutting: authentication, multi-user or sharing, import and export, notifications, extensibility (plugins, skills, commands), observability visible to users.
   Group the result into capability areas and mark each as complete, partial (backend without UI, UI without backend, behind a flag) or planned (only in docs or TODOs).
4. **Map the journeys.** Pick the three to five journeys that matter most (first run, the daily core loop, recovery from failure, collaboration, upgrade). For each, walk the steps through the code and note where it is smooth, where it breaks, and where a step needs knowledge the product does not give.
5. **Find gaps and tensions.** Look for: capability areas with no entry point, entry points with no capability, two ways to do one thing, features that cannot be discovered, missing feedback after actions, missing states (empty, error, permission), settings that exist only in config, and promises in docs that the code does not keep.
6. **Form directions.** Propose two to four options. Each has a one-line thesis, the user and job it serves, the evidence for it, the repositories and areas it would touch, the main risk, and what to check first. Include "do less" or "consolidate" when the evidence points there.
7. **Recommend and hand off.** Say which option you would take and why, name the open questions only the owner can answer, and offer the next step: a PRD (`prd-writing`), stories (`user-stories`), a ranked list (`roadmap-prioritization`) or a testable hypothesis (`define-hypothesis`).

## Reading code for product signals

| Signal | Where to look | What it tells you |
| --- | --- | --- |
| Navigation and routes | router files, layout and sidebar components | what the product presents as its main areas |
| Endpoints and commands | controllers, gRPC services, CLI command tables | what the system can do, including things no UI shows |
| Feature flags and settings | config schemas, settings pages, environment switches | unfinished, optional or enterprise features |
| Copy and i18n files | locale YAML or JSON | the product's vocabulary and promises |
| TODO, FIXME, "not implemented" | source and issues | known gaps |
| Tests and fixtures | test names, sample data | the behaviors the team protects |
| Release notes and commit history | changelogs, recent commits | direction of travel and pace |

## Output format

One document, in this order, short enough to read in one sitting:

1. **Product in one paragraph**: what it is, for whom, and the question asked.
2. **Scope**: repositories and their roles.
3. **Capability map**: a table of area, what users can do, delivered by (repository and path), status (complete, partial, planned).
4. **Journeys**: for each journey, the steps, the friction points and the evidence.
5. **Gaps and tensions**: a numbered list, each with evidence and severity (blocks users, slows users, cosmetic).
6. **Directions**: the options as described in the workflow, then the recommendation.
7. **Open questions**: for the owner, each with the decision it blocks.

## Checklist

- [ ] All repositories in scope are described as one product, with each one's role
- [ ] Every capability and gap cites a path, route, command or document
- [ ] Inferences are marked as inferences
- [ ] At least three journeys are walked through the code, not guessed
- [ ] Options include a consolidate or do-less choice when the evidence supports it
- [ ] No invented users, metrics or market claims
- [ ] Open questions have a clear owner role
- [ ] Nothing in the repositories was changed

## Common pitfalls

- Reviewing each repository separately and never joining them into one journey.
- Listing modules and classes instead of user-visible capabilities.
- Calling something missing when it exists behind another name or a flag; search the other repository before claiming a gap.
- Proposing features with no link to a user job or to evidence in the code.
- Treating documentation as truth when the code disagrees, or the reverse, without saying which one you trust.
- Turning the review into a refactoring plan. Technical debt matters here only when it blocks a user outcome.
