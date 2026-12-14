---
name: roadmap-prioritization
description: >
  Prioritize and sequence work: compare items by impact and effort, use RICE-style scoring carefully, account for dependencies and deadlines, arrange items into now, next and later, and explain the trade-offs to stakeholders. Use when asked to rank a backlog, decide what to build first, draft a roadmap, or justify why something was deferred.
  Triggers: prioritize, prioritization, roadmap, now next later, RICE, impact effort, sequencing, backlog ranking, 优先级, 路线图, 排期, 优先级排序, 取舍, 先做什么.
---

# Roadmap prioritization

Prioritization decides what to do first, what to do later and what not to do. A roadmap is a sequence of commitments with their reasons, and it must show trade-offs, not only a list of features. This skill covers the scoring methods and their limits, how to account for dependencies and deadlines, how to lay items out as now, next and later, and how to communicate what was deferred and why. Scores are inputs to a decision; they are not the decision.

## When to use

- A backlog has more candidate items than the team can build in the planning period.
- Stakeholders disagree on what should come first.
- A roadmap needs to be drafted, reviewed or re-sequenced after new information.
- An item was deferred and the reason must be explained.

## Core principles

1. Compare items against the same goal. An item that serves no stated goal is a candidate for removal, however good it sounds.
2. Use scoring to surface disagreement, not to hide it. The conversation about why two scores differ is often the most useful part.
3. Estimate effort with the people who will do the work. Effort estimates from outside the team are usually wrong in a predictable direction.
4. Respect dependencies and deadlines before rank order. A high-scoring item that waits on an unfinished platform change is not next.
5. Be explicit about confidence. An estimate with no evidence should score lower than one backed by data, and the score should show it.
6. Use now, next and later as time horizons with a commitment level, not as exact dates. "Now" is committed, "next" is likely, "later" is an intent.
7. Revisit the order on a fixed cadence, and when new evidence arrives.

## RICE and other scores

RICE scores an item as (Reach × Impact × Confidence) ÷ Effort. Reach is the number of people or events per period, Impact is a relative scale (for example 0.25 to 3), Confidence is a percentage, and Effort is in the same person-time unit for all items.

Pitfalls with RICE and similar scores:

- Reach and Impact are not on the same scale across items. Define the units and the scale before scoring.
- High-precision numbers from guesses imply certainty that does not exist. Use the scale; do not argue about the decimals.
- Effort in calendar time is not person time. Two items with the same effort can take different calendar time because of reviews, approvals and dependencies.
- Confidence is often set to 100% for the favorite item. Require a source for each confidence level.
- Scores ignore strategic value and risk reduction, such as security fixes or work that unblocks several teams. Add those as explicit criteria or as a separate track.

A simple impact and effort grid (high-impact, low-effort first) is often enough for a first pass.

## Workflow

1. **Set the goal and horizon.** State the outcome for the period (for example a metric or a customer commitment) and the planning window.
2. **List candidates.** Collect items with a one-line description, the goal they serve and the requester.
3. **Gather evidence.** For each item, note the evidence for its impact and the basis for its effort estimate.
4. **Score.** Use one method consistently. Write the units, the scale and the source for each input.
5. **Map dependencies.** Mark items that must come first, and items that share a team or system and cannot run in parallel.
6. **Apply constraints.** Place deadlines, commitments, compliance work and blocking items before the scored order.
7. **Sequence.** Arrange items into now (committed for this period), next (likely, pending evidence) and later (intended, unscheduled). Keep now small enough to finish.
8. **Communicate trade-offs.** For each item not in now, say what it would displace and what would change if it moved up.
9. **Review.** Re-score when new evidence arrives, and record why an item moved.

## Checklist

- [ ] Each item is tied to a stated goal
- [ ] Score inputs have units, scales and sources
- [ ] Effort came from the people who will do the work
- [ ] Dependencies and deadlines are respected in the sequence
- [ ] Now contains only what the team can realistically finish
- [ ] Each deferred item has a reason and a trigger for reconsidering it
- [ ] Risk-reduction and platform work are visible, not hidden in other items

## Common pitfalls

- Ranking by the loudest requester or by the most recent request.
- Treating a score as precise because it has decimal places.
- Putting an item in now that depends on an unscheduled item.
- Counting effort without the cost of testing, documentation, support and rollout.
- Presenting a roadmap as dates and promises when it is a set of intentions.
- Deferring security, reliability and data-quality work because it does not score well on reach.
- Never removing anything, so the roadmap grows and nothing is clearly next.

## Communicating trade-offs

- Lead with the goal and the chosen sequence, then the reasons.
- For each deferred item, state the cost of deferring it and the condition under which it would move up.
- Show the options considered when stakeholders disagree, with the evidence for each.
- Avoid promising dates for later items. Describe them as intent and say what would change the order.

## Output format

A table of items with columns: item, goal served, evidence, effort, dependencies, score (if used), horizon (now, next, later), and reason. Follow it with a short paragraph on the main trade-offs and a list of decisions the stakeholders must make.
