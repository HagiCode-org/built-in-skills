---
name: game-design-document
description: >
  Write and maintain a game design document (GDD): pitch, pillars with tests, core loop, systems, content plan, UX flow, scope and MVP, milestones, risks and a living-document practice.
  Use when starting a game or prototype, asked to write a GDD, design brief or feature spec for a game, or when a team's design decisions are scattered and need one reference.
  Trigger phrases: game design document, GDD, game pitch, design pillars, core loop, MVP scope, vertical slice, game spec, 游戏策划文档, 游戏设计文档.
---

# Game design document

A game design document (GDD) records what the game is, why it is that way, and what the team must build to make it. Its job is to make decisions visible and checkable, not to be a complete encyclopedia. A good GDD is short enough to read in one sitting for its core, with detail linked off for each system. This skill gives the structure and the practice.

## When to use

- Starting a new game, a major expansion, or a prototype that needs a shared target.
- Writing a design brief for one system (combat, economy, a mode) that has to fit the whole game.
- Turning scattered chat decisions and slide decks into one reference.
- Not a replacement for a technical design or a level-specific brief; link to those.

## Core principles

1. Decide, then document. A GDD that lists options without a choice does not help the team.
2. Pillars must be testable. "Fun" is not a pillar. "Every fight is decided by positioning, not stats" is one, because a feature can fail it.
3. Scope is part of design. Each system and content item needs a production cost estimate and a place in the MVP or a later phase.
4. Describe interactions, not only features. A system is defined by what it reads, what it changes, and what other systems do with the result.
5. Keep it alive. A stale GDD is worse than none because people trust it.

## Recommended structure

1. Pitch: one sentence, then one paragraph. Genre, player fantasy, hook, target platform, and comparable games used only as reference points.
2. Pillars: three to five, each with a one-line test ("a feature that breaks this is rejected or redesigned").
3. Core loop: the moment-to-moment cycle (action, feedback, reward, decision) and how it repeats.
4. Meta loop: what carries across sessions and why players return.
5. Player experience: target audience, session length, emotions to create, and what the player should understand at each stage.
6. Systems: for each system, purpose, rules, inputs and outputs, dependencies, and a link to its detailed spec.
7. Progression and economy: the curves and resources, linked to the balance document.
8. Content plan: the number of levels, characters, items or missions per phase, with production estimates.
9. UX flow: main screens, navigation between them, and the control scheme per platform.
10. Art, audio and tone: a brief direction with references, not a full style guide.
11. Technical constraints: platforms, performance targets, and what the engine must support.
12. Scope: MVP, vertical slice, full release, and the explicit list of what is out.
13. Milestones and risks: each risk with its likelihood, impact, owner and mitigation.
14. Open questions and decision log: each decision with date, reason and who decided.

## Workflow

1. Write the pitch and pillars first, and test them with two or three people outside the project.
2. Draw the core loop on one page and check that each step has a system behind it.
3. List systems, then mark each as MVP, slice or later. Cut anything without a pillar link.
4. Estimate content by production cost and link it to milestones.
5. Write the UX flow with a single diagram of screens and navigation.
6. Name the top risks, especially technical unknowns, and plan a prototype for each.
7. Review with the leads; record each decision and its reason in the log.
8. Set an owner, a version number and a review cadence, for example at each milestone.

## Living-document practice

- Keep one source of truth. If the spec lives in a wiki, the repository and slides link to it rather than copy it.
- Change the document in the same step as the decision. Record the change in a changelog section with date and author.
- Mark each section with a status: draft, approved, in build, shipped, or deprecated.
- Archive removed features instead of deleting them, so the reason stays visible.
- Review the pillars at each milestone; if a feature keeps failing a pillar, the pillar or the feature needs a decision.

## Checklist

- Pitch fits in one paragraph and names the player fantasy.
- Every pillar has a test that can fail.
- The core loop is written and each step maps to a system.
- Every system has inputs, outputs and dependencies.
- Scope has an MVP and an explicit out-of-scope list.
- Content is estimated and tied to milestones.
- Risks have owners and mitigations.
- The decision log and version are current.

## Common pitfalls

- A 200-page document nobody reads. Keep the core short and link the rest.
- Generic pillars such as "fun", "immersive" or "deep" that every feature passes.
- Systems described as features with no rules or interactions.
- A content plan that ignores the team's real capacity.
- Decisions made in meetings and never written down.
- Treating the GDD as a contract instead of a working tool that changes.

## Output format

Deliver the GDD as one Markdown document with the sections above (short sections, links for detail), plus a list of open questions and the decisions the user must make. Mark anything estimated as an estimate and state the assumption behind it.
