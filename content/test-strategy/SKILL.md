---
name: test-strategy
description: >
  Decide what to test and at which level: unit, integration or end-to-end, using risk, the test pyramid
  or trophy, test data, determinism, mocking boundaries and coverage as a signal. Use when the user asks
  what tests to write, whether a change needs a regression test, how to split a test suite, how to review
  an existing suite for weak spots, or why coverage numbers do not show quality.
---

# Test strategy

## Purpose

Choose the cheapest test that would catch a realistic failure, and keep the suite fast, deterministic and trusted. This skill is about the decision: what to test, at which level, with which doubles. For browser tests use the `e2e-playwright` skill; for the framework-specific testing style of a language, use that language's skill.

## When to use

- Planning tests for a feature, bug fix or refactor.
- Deciding whether a behaviour needs a unit test, an integration test or an end-to-end test.
- Reviewing a test suite that is slow, flaky, or does not catch regressions.
- Someone asks "is our coverage enough" or wants a coverage gate.

## Core principles

1. **Test behaviour, not implementation.** A good test fails when a user-visible or contract-level behaviour breaks, and survives an internal refactor.
2. **Match the level to the risk.** Pure logic with many branches gets unit tests. Interaction between modules, databases or queues gets integration tests. A few critical journeys get end-to-end tests.
3. **Prefer fewer, more meaningful tests over many shallow ones.** The classic pyramid (many unit, fewer integration, few e2e) is a good default. The trophy shape (most value in integration tests) fits systems that are mostly glue between services. Choose by where the bugs actually occur.
4. **Every fixed bug gets a regression test** written first, at the lowest level that reproduces it. Confirm it fails before the fix and passes after.
5. **Tests must be deterministic.** Control time, randomness, network and ordering. A test that fails one run in twenty is a defect in the suite.
6. **Coverage is a question, not an answer.** Line coverage shows code that never runs; it does not show that assertions check anything.

## Workflow

1. **List the behaviours** the change affects, in plain sentences ("an expired token is rejected with 401").
2. **Rank each by risk**: likelihood of change times cost of failure (money, data loss, security, many users).
3. **Assign a level** with the table below. Write the cheapest level that can observe the behaviour.
4. **Choose the boundary to fake.** Fake the things you do not own and that are slow or nondeterministic (payment provider, email, clock). Do not fake the unit under test or the database layer you rely on, unless the test is explicitly a unit test.
5. **Set up test data** with builders or factories that produce valid objects with overrides, not shared fixtures that many tests mutate.
6. **Write the assertion first in words**, then the test. One behaviour per test; several asserts on the same outcome are fine.
7. **Run it against a deliberate break** (change the code path or comment out the check) to confirm the test fails for the right reason.

| Level | Use for | Typical cost | Watch for |
| --- | --- | --- | --- |
| Unit | Pure functions, parsing, rules, calculations, state machines | Milliseconds | Over-mocking; testing private details |
| Integration | Repositories against a real database, HTTP handlers, message consumers | Seconds | Shared state, slow setup, leaked containers |
| Contract | Agreements between a consumer and a provider | Seconds | Drift when only one side runs tests |
| End-to-end | Critical user journeys across the full stack | Tens of seconds | Flakiness, high maintenance |
| Manual or exploratory | New UX, unclear requirements, visual judgement | Human time | Not repeatable; capture findings as tests after |

## Mocking boundaries

- Mock **external systems** (third-party APIs, email, payment), and **non-determinism** (clock, random, UUIDs) through injected interfaces.
- Prefer **real in-memory or containerised dependencies** for databases and queues over mocks of query builders. Mocks of ORMs hide SQL errors.
- A mock that is never verified against the real system is a guess. Keep a small set of contract or integration tests that hit the real thing, in a separate job if slow.

## Test data

- Generate data through builders; name values so failures read clearly.
- Make every test create its own records. Do not depend on rows left by another test or on a seed that someone edits.
- Keep sensitive-looking values fake and obviously synthetic. Never copy production data into the suite.

## Reviewing an existing suite

- [ ] Run it three times in a row. Any difference in outcome is a finding.
- [ ] Find the slowest 10 tests and ask whether each needs its level.
- [ ] Check for tests with no assertion, or assertions that always pass (`expect(true)`, snapshots accepted without review).
- [ ] Delete or rewrite tests that duplicate each other at the same level.
- [ ] Look at the last ten bugs. Did a test exist that should have caught each? If not, why not?
- [ ] Check that skipped and quarantined tests have an owner and a date.
- [ ] Mutation testing (for example, a tool that changes operators in the code) can show assertions that check nothing. Check current tooling for your language before adopting it.

## Coverage as a signal

- Use coverage to find **untested areas** in high-risk code, not as a target to reach.
- A gate on a number encourages assertion-free tests. If you add a gate, set it at the current level so it stops regression, and pair it with review of new code.
- Branch coverage is more informative than line coverage for logic-heavy code.

## Common pitfalls

- Testing the framework (checking that the ORM saves a row) instead of your rule.
- Snapshot tests accepted without reading the diff, so they assert whatever the code currently does.
- Sleeps and fixed timeouts to "fix" timing. Replace them with a condition or an injected clock.
- A large end-to-end suite used to check every validation message. Push those checks down to unit tests.
- Tests that rely on execution order or on a shared global variable.
- Deleting a failing test instead of finding out whether the behaviour is still required.
