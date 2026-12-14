---
name: playtest-feedback
description: >
  Run playtests and act on the feedback: define goals, follow a protocol that separates observation from opinion, ask good questions, synthesize notes, rate severity, and plan the next iteration.
  Use when planning or running a playtest, reviewing playtest notes or session recordings, deciding which feedback to act on, or when a team argues over what players "really" meant.
  Trigger phrases: playtest, playtesting, playtest feedback, user testing game, think aloud, session notes, severity, iteration plan, 玩家测试, 试玩反馈, 测试结论.
---

# Playtest feedback

A playtest shows what players do with the game and what they think of it. The value comes from watching what happens, separating it from what people say they want, and turning the pattern into a small set of decisions. This skill covers planning a playtest, running it without bias, synthesizing notes, rating severity, and turning findings into the next iteration.

## When to use

- Planning a playtest for a prototype, a level, a tutorial, a feature or a build.
- Running a session, or reviewing notes and recordings from one.
- Turning a pile of comments into prioritized changes.
- Deciding whether a single strong opinion should change the design.
- Not for market research surveys alone; use playtests for behavior, and surveys for broad attitudes.

## Core principles

1. Decide the question before the session. "Can a new player find the crafting menu without help?" is testable; "what do players think?" is not.
2. Observe behavior first. What the player did, in order, with timestamps, is more reliable than their summary afterward.
3. Separate observation from opinion. "I died three times without seeing the exit" is an observation. "Add more guns" is a proposed fix, and it may hide a real problem.
4. Do not help during the session. Helping hides the problem you came to find. Only intervene for safety or to end a broken session.
5. Act on patterns. One player's strong reaction is a lead to check; the same problem in several sessions is a finding.

## Planning

1. Write two to four goals as testable questions.
2. Define the target players and recruit people who match them. Avoid colleagues and friends for first-time tests; they know too much.
3. Choose the build: state its version and known bugs, so problems can be traced.
4. Write the task list: what the player is asked to do, phrased as a goal without a hint about how.
5. Prepare consent, recording rules and a short pre-session questionnaire on experience.
6. Decide who observes, who takes notes, and how each note is tagged (time, task, behavior, quote).
7. Run a dry session with a colleague to check the tasks, the build and the timing.

## Running the session

- Begin by explaining that the game is being tested, not the player; ask them to think aloud.
- Keep the introduction neutral. Do not explain controls beyond what a real player would get from the build.
- Use silence. When a player is stuck, wait before asking; then ask a neutral question such as "what are you looking for?"
- Ask open follow-up questions: "What did you expect to happen?", "What did you just try?", "What would you do next?"
- Avoid leading questions such as "Was that confusing?" Ask what happened instead.
- Record the time of each stall, death, retry, quit and exclamation.
- Stop the session when the goals are answered or the player is tired; do not extend it to get more praise.
- End with a short debrief: one or two open questions, then thanks. Do not defend the design.

## Observation versus opinion

- Observation: what the player did, saw, said about a specific moment, with a time.
- Opinion: a suggestion, a judgment, a comparison, or a prediction about what others will feel.
- Record both, mark which is which, and give observations more weight.
- Be careful with comparisons ("it is like game X") and preferences ("I want a bigger map"). Ask what problem the preference solves.
- Watch for the say-do gap: a player who says the game is easy but dies repeatedly on the same spot has a difficulty problem.

## Synthesis

1. Transcribe or tidy the notes into one table: session, time, task, observation, quote, and tag.
2. Cluster the observations by the underlying problem, not by the first suggestion made.
3. Count how many sessions hit each problem, and how many players were affected at each step.
4. Separate single incidents from repeated patterns; keep single incidents as leads to test.
5. Check each cluster against the goals. Note which questions were answered and which remain open.
6. Remove notes that depend on a bug or a setup mistake, and log the bug separately.

## Severity

Rate each finding on two axes:

- Impact: blocker (player cannot progress or understand the core loop), major (large friction or a broken feeling in a common path), minor (small friction or a rarely used path), cosmetic (appearance or wording only).
- Frequency: how many sessions and how many players hit it.
- A blocker seen once in a rare path can rank below a minor issue seen in every session; state both ratings rather than merging them silently.

## Iteration plan

1. Choose the top three to five findings by severity and frequency.
2. For each, write the proposed change, the expected effect, and the observation that will show it worked.
3. Change one or two things per iteration where possible, so the cause of any change is clear.
4. Re-test with a focused session that targets the changed area, and optionally a short sanity run of the whole flow.
5. Log decisions: what was changed, what was rejected and why, and what remains open.
6. Close the loop with the players or the team: share what changed, so the next session has context.

## Checklist

- Goals are written as testable questions before the session.
- Testers match the target players and have not seen the build before, when first-time behavior matters.
- The build version and known bugs are recorded.
- Facilitator did not help during tasks; the protocol was followed.
- Notes separate observation from opinion, with timestamps.
- Findings are clustered by problem and counted by sessions.
- Severity and frequency are both recorded.
- The iteration plan names the change, the expected effect and the metric to check.

## Common pitfalls

- Asking players whether they liked the game as the main question.
- Taking the first suggestion as the fix and ignoring the underlying problem.
- Recruiting only friendly testers and reporting their praise as evidence.
- Changing the design after one session without checking for a pattern.
- Mixing bugs with design problems, so a broken build looks like a bad design.
- Running too many changes at once, so no one can tell what helped.

## Output format

Report a playtest as: goals and their answers, build and participants, the top findings with observation, count of sessions, severity and frequency, the proposed change for each, and the open questions for the next session.
