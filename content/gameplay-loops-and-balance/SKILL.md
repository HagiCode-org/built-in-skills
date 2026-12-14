---
name: gameplay-loops-and-balance
description: >
  Design gameplay loops and balance a game: core and meta loops, economy faucets and sinks, progression curves, difficulty tuning, spreadsheet and simulation methods, telemetry, and common balance traps.
  Use when designing a core loop or meta loop, building or checking an economy, tuning difficulty or progression numbers, or diagnosing why players quit, hoard, or find one strategy dominant.
  Trigger phrases: game balance, gameplay loop, economy faucet sink, progression curve, difficulty tuning, balance spreadsheet, dominant strategy, telemetry, 数值平衡, 经济系统, 循环设计.
---

# Gameplay loops and balance

A gameplay loop is the repeated cycle a player performs; balance is the tuning of numbers so that the loop rewards skill and choice at a pace the player can feel. Balance is never finished. It is adjusted with evidence from simulation and telemetry, one variable at a time. This skill gives the method, the vocabulary, and the traps.

## When to use

- Designing a core loop (moment-to-moment) or a meta loop (session to session, or season to season).
- Building or auditing a resource economy with currencies, drops, crafting and shops.
- Setting difficulty curves, damage and health numbers, or upgrade costs.
- Diagnosing a problem: players stall, hoard currency, pick one build, or skip content.
- Not for visual polish or story pacing; see the level and progression skill for level-specific pacing.

## Core principles

1. Set targets before numbers. State the goal first, such as "a new player buys their first upgrade within the first session", then tune values to meet it.
2. Every loop step has a purpose. If an action gives no feedback, reward or decision, it is padding.
3. Economies need both sources and sinks. Faucets add a resource; sinks remove it. A resource with no sink inflates until it means nothing.
4. Choices must be real. A choice is real when options are close in value and each is best in some situation.
5. Change one variable at a time, record it, and keep the evidence.

## Core and meta loops

- Core loop: action, feedback, reward, decision. Measure it by how many seconds each cycle takes and whether the player makes a meaningful choice in it.
- Meta loop: what carries across sessions (progression, unlocks, collection, goals). It should give a reason to return, not replace the core loop's fun.
- Check that the meta loop does not require the core loop to be grindy to be worth doing. If the reward is only time, players quit or pay.
- Map every loop as a diagram with its timers and gates.

## Economy: faucets and sinks

- List every faucet (drops, quests, daily rewards, sales) and every sink (crafting costs, repairs, upgrades, cosmetic purchases, fees).
- Keep a rough balance: for each currency, total expected faucet per session should roughly match sink per session at the target progression point. Check it at several points in the curve, not only at launch.
- Separate currencies by purpose where possible: earned currency, premium currency, and bound versus tradable items.
- Watch for inflation: rising prices with no matching sink, and resources that accumulate with nothing to spend them on.
- In multiplayer or trading economies, model the market before launch; players will find every arbitrage.

## Progression curves

- Define the shape before the numbers: linear, exponential, polynomial or logistic, each with a reason. Exponential costs with linear reward feel steep; check the ratio at each step.
- Plot the curve: cost per level, reward per level, time per level. The time-to-reward curve is the one players feel.
- Add plateaus and milestones where players can stop or feel a leap.
- Test both ends: the first hour must be quick to reward, and the late game must not require an unrealistic time.

## Difficulty

- Tune difficulty against the player's skill and the tools they have, not against a number alone. A boss that is hard only because its numbers are inflated teaches nothing.
- Use a few explicit knobs (enemy health, damage, spawn rate, time limit, player resources) and document what each does.
- Offer difficulty options deliberately, and state what changes for rewards and leaderboards.

## Methods: spreadsheets and simulation

1. Build a spreadsheet with one row per unit, item or level, inputs in clearly marked cells, and formulas for derived values. Avoid hard-coded numbers inside formulas.
2. Compute time-to-goal and resource totals per session from the sheet before any playtest.
3. Simulate where randomness matters: drop rates, damage variance, matchmaking. Run enough trials to see the spread, not one result.
4. Record each change in a balance log: date, variable, old value, new value, reason, and the evidence that prompted it.
5. Use a version tag for each balance pass, so a regression can be traced.

## Telemetry

- Instrument the loop: time per level, deaths and retries per level, purchase funnels, resource balances over time, item usage and win rates per build.
- Compare cohorts (new versus returning players) and measure at fixed time points.
- Treat telemetry as a question generator. It shows where players struggle; playtests and interviews show why.
- Respect privacy: collect what you need, state it in the privacy notice, and aggregate where possible.

## Common balance traps

- Dominant strategy: one build or item wins everything. Fix by adding a counter, a cost, or a situation where it is weaker.
- Runaway economy: resources keep growing, so the late game has no meaningful costs.
- Pay-to-skip grind walls: the grind is designed to sell time, so players feel forced rather than rewarded.
- Power creep: each new item outclasses older ones, making old content worthless.
- Dead choices: options that look different but produce the same result.
- Illusion of choice: many items with near-identical values and no clear reason to pick one.
- Feedback loops that snowball: the leader gets stronger automatically, ending the match early.
- Tuning by feel alone with no record, so changes cannot be reversed or explained.

## Workflow

1. Write the target for each loop and each curve.
2. Build the spreadsheet and check totals and time-to-goal against the targets.
3. Simulate the random parts and look at the spread of outcomes.
4. Playtest the change with a small group, watching for stalls and dominant choices.
5. Instrument the key metrics and compare them with the spreadsheet predictions.
6. Make one change at a time, log it, and re-check.

## Checklist

- Each loop has a stated target and measured timing.
- Every currency has at least one sink and a rough faucet-to-sink balance.
- Progression curves are plotted and tested at both ends.
- Choices are checked for dominance and for real differences.
- Difficulty knobs are documented.
- Balance changes are logged with evidence.
- Telemetry covers the main loop and economy.

## Common pitfalls

- Setting numbers from a competitor's game without knowing its context.
- Balancing the average player and ignoring the cases at the edges.
- Adding a new currency to fix a problem that a sink would fix.
- Trusting a spreadsheet without a playtest, or a playtest of six people without data.
- Changing five variables at once and not knowing which one helped.

## Output format

Report a balance pass as: target, current numbers, problem with evidence, the single change proposed, the predicted effect, and the metric to check afterwards.
