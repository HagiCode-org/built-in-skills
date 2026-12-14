---
name: prd-writing
description: >
  Write a product requirements document (PRD) that a team can build and test against: problem and users, goals and non-goals, functional requirements, acceptance criteria, success metrics, risks, dependencies and open questions. Use when asked to write, draft or review a PRD, a feature spec, a product brief or a requirements page.
  Triggers: PRD, product requirements, requirements doc, feature spec, product brief, 需求文档, 产品需求, PRD 撰写, 功能规格, 需求评审.
---

# PRD writing

A product requirements document states what a product change must do and why, in enough detail for design, engineering, QA and the business to agree on the same thing. It describes the problem and the outcome, not the implementation. It is short enough to be read before a review, and precise enough that a tester can tell whether a requirement is met. This skill gives the section order, the rules for each section and the checks to run before the PRD is shared.

## When to use

- A new feature, workflow or product area needs agreement before building.
- A change affects several teams and needs one shared statement of scope.
- An existing feature is being redesigned, and the old behavior must be stated before it changes.
- A reviewer asks for a PRD to be tightened, or for missing sections to be added.

## Core principles

1. Start from the problem. Describe who has it, how they handle it today, and what it costs them. A solution with no problem statement is a guess.
2. Name the users and their context. "Users" is not a segment. State the role, the situation and the frequency.
3. Separate goals from non-goals. Non-goals prevent scope creep and settle arguments early.
4. Write each requirement as an observable behavior the team can test. Avoid "fast", "intuitive" and "robust" without a measure.
5. Keep implementation choices out of the requirements unless they are constraints (a legal rule, a platform limit, an existing contract). Put proposed designs in an appendix or a linked document.
6. Make every requirement traceable: an ID, a priority, and at least one acceptance criterion.
7. Record open questions with an owner and a due point. An open question hidden in the text becomes a defect later.

## Section order

1. **Summary**: the problem, the proposed change and the expected outcome, in one paragraph.
2. **Background and problem**: the current behavior, evidence (data, support tickets, research), and the cost of doing nothing.
3. **Users and scenarios**: the target users, their jobs to be done, and the main scenarios.
4. **Goals and success metrics**: each goal with a metric, a baseline and a target, and the time window.
5. **Non-goals**: what this PRD deliberately does not cover.
6. **Requirements**: numbered functional requirements, each with priority (must, should, could) and rationale.
7. **Acceptance criteria**: testable conditions per requirement or per scenario.
8. **Non-functional requirements**: performance, accessibility, localization, privacy, security, reliability, as they apply.
9. **Dependencies and assumptions**: other teams, systems, data and decisions the plan relies on.
10. **Risks and mitigations**: what could go wrong, how likely and how severe, and the response.
11. **Open questions**: each with an owner and the decision it blocks.
12. **Rollout and measurement**: phases, feature flags, migration of existing data or users, and how success is measured after release.
13. **Revision history**: date, author role and summary of changes.

## Workflow

1. Confirm the problem with the requester in one sentence. If the sentence cannot be written, stop and gather evidence first.
2. Interview or read the materials: research, support logs, analytics, and the current behavior of the product.
3. Draft the summary, background and users. Review them before writing requirements.
4. Write goals and non-goals together, so each goal has a boundary.
5. Write requirements as numbered statements. Give each a priority and a rationale.
6. Write acceptance criteria for each requirement or scenario, in the form of observable results.
7. Fill non-functional requirements, dependencies, risks and open questions.
8. Review the whole document for consistency: every goal is served by a requirement, and every requirement serves a goal.
9. Share for review with a named list of decisions needed.

## Checklist

- [ ] The problem is stated with evidence and the cost of inaction
- [ ] Users are named by role and context, not as "everyone"
- [ ] Each goal has a metric, a baseline, a target and a time window
- [ ] Non-goals are explicit
- [ ] Every requirement is numbered, prioritized and testable
- [ ] Acceptance criteria exist for each requirement or scenario
- [ ] No vague adjectives remain without a measure
- [ ] Dependencies, risks and open questions have owners
- [ ] The document says what happens to existing users or data

## Common pitfalls

- Writing the solution first and reverse-engineering the problem.
- Listing features without the behavior each one must show.
- Hiding decisions in "should" statements that nobody owns.
- Missing error, empty and permission states, which often make up most of the work.
- Setting a target with no baseline, so success cannot be judged.
- Letting the PRD drift from what was built; record decisions in the revision history.
- Making the PRD so long that reviewers stop reading. Move detail to linked documents.

## Output format

A single document in the team's template, with the sections above in order. Use tables for requirements (ID, statement, priority, acceptance criteria) and for risks (risk, likelihood, impact, mitigation, owner). End with a short list of decisions needed and their owners.
