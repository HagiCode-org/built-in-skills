---
name: user-stories
description: >
  Write user stories with clear acceptance criteria in Given/When/Then form, split large stories into smaller ones, check them against INVEST, and cover edge cases and error states. Use when asked to turn a feature or PRD into backlog items, write acceptance criteria, split an epic, or review a story before sprint planning.
  Triggers: user story, user stories, acceptance criteria, Given When Then, INVEST, epic, backlog item, story splitting, 用户故事, 验收标准, 故事拆分, 需求拆分, 待办项.
---

# User stories

A user story is a short statement of a need from a user's point of view, with the conversation and the acceptance criteria that make it clear enough to build and test. It is a placeholder for a conversation, not a complete specification. This skill covers the story format, acceptance criteria in Given/When/Then form, splitting stories that are too big, checking a story against INVEST, and listing the edge cases that stories usually miss.

## When to use

- Turning a feature, PRD or epic into backlog items.
- Writing acceptance criteria for a story that is about to be built.
- Splitting an epic or a story that does not fit in one iteration.
- Reviewing stories before planning, to find the ones that cannot be tested.

## Core principles

1. Write the story from one role, for one need, with a reason: "As a <role>, I want <capability>, so that <benefit>." The "so that" clause shows why the story matters; drop it only when it adds nothing, and say so.
2. A story names a user, not a system component. "As the API" is a task, not a user story.
3. Acceptance criteria describe observable behavior. They are the conditions under which the story is done, and each one should be checkable by a tester.
4. Use Given/When/Then for scenarios: Given a starting state, When an action happens, Then an observable result follows. One scenario checks one behavior.
5. Cover the non-happy paths: invalid input, empty data, permissions, timeouts, concurrency, interrupted actions, and the first-time versus returning user.
6. Use INVEST to judge a story: Independent, Negotiable, Valuable, Estimable, Small, Testable.
7. Keep the story as a conversation starter. Details that need a decision go into open questions, not into invented criteria.

## Format

```
Title: <short noun phrase>
Story: As a <role>, I want <capability>, so that <benefit>.
Acceptance criteria:
- Given <state>, when <action>, then <result>.
- Given <state>, when <action>, then <error or limit result>.
Notes: <assumptions, links to the PRD requirement, open questions>
```

## Workflow

1. List the roles who use the feature and the goal each one has.
2. Draft one story per role-goal pair. Use the user's words where the source gives them.
3. Write the happy-path acceptance criteria first, as Given/When/Then.
4. Add criteria for each error, empty, permission and limit case you can name.
5. Check each story against INVEST. If one fails, fix it or split it.
6. Split stories that are too large. Common split lines: by workflow step, by business rule, by data variation, by platform, by role, and happy path before edge cases. Each split story must still deliver something a user can see or use.
7. Check dependencies between stories. Reorder or merge them where a story cannot be tested without another.
8. Record open questions in the notes, with the person who can answer them.
9. Walk the list with the team and confirm each acceptance criterion is testable.

## Checklist

- [ ] Each story has one role, one capability and one reason
- [ ] Acceptance criteria are Given/When/Then, one behavior each
- [ ] Error, empty, permission and limit cases are covered or explicitly out of scope
- [ ] The story passes INVEST, or the failing part is recorded and handled
- [ ] A tester could decide pass or fail for each criterion without asking the author
- [ ] Dependencies on other stories are listed
- [ ] Open questions are written down with an owner

## Common pitfalls

- Stories that describe a screen or an API rather than a user goal.
- Criteria such as "works correctly" or "is fast", which cannot be tested.
- Splitting by layer (database, API, UI) so that no story delivers anything usable.
- Packing several behaviors into one scenario, which makes failures hard to read.
- Writing only the happy path, and discovering the error handling after the sprint.
- Adding "so that" clauses that restate the story, which wastes reviewers' time.
- Treating the acceptance criteria as the full specification and skipping the conversation.

## Output format

A list of stories in the format above, grouped by epic or feature, with the INVEST result or a note for any story that fails it. For a split, show the parent epic and each child story, with the split line used. End with the open questions and the dependency order.
