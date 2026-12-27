---
name: quota-dispatch
description: Use when HagiCode sends a quota notice or a dispatch command in a session, or when the system message reports remaining quota - read what is advice and what is a system limit, choose to continue, slow down, wrap up or suspend, save a checkpoint, and report the choice in a hagi-quota-decision block
---

# Quota dispatch

HagiCode watches the usage quota that your agent type shares with other sessions. It tells you when the level changes, and the user can send a command about how to spend what is left.

## Where you see it

- **At session start**, the system message carries the current reading and the rule that applies to this session.
- **Later**, a notice arrives while you work, or in front of your next message. A notice is written by the system, not by the user.

A notice states the remaining quota, the limiting window, its reset time, whether the data is valid, what is advice, what is a system limit and what you may decide. Act on the notice you received. It is complete on its own.

## Levels

| Event | Meaning |
|---|---|
| notice | Remaining quota reached the warning threshold |
| tight | Two thirds of the threshold |
| critical | One third of the threshold |
| exhausted | Nothing left in the strictest window |
| surplus | Quota will be left unused when the window resets |
| recovered | A fresh reading shows the quota is back |
| stale | There is no fresh reading, so the numbers may be wrong |

The quota is one balance shared by every session that uses it. No part of it is reserved for you.

## Advice and limits

**Advice** is what the user's policy or command asks for, such as slowing down or wrapping up. You decide how to follow it, within the work you were already asked to do.

**A system limit** is enforced by HagiCode whatever you decide: the pause line pauses the session, and the sprint limits refuse new child sessions.

Neither one changes your permissions, your sandbox or the scope of the task. A sprint command is not a request for new features.

## The four decisions

- `continue`: keep going as before.
- `slow`: finish the current step with fewer tool calls, smaller reads and no optional work or parallel children.
- `wrapUp`: finish what is half done, verify it, and report what remains.
- `suspend`: save a checkpoint and stop. HagiCode pauses the session when the run ends.

## Checkpoint before you suspend or wrap up

Leave the work so that you, or another agent, can continue without this conversation:

1. Make sure no file is half edited and no command you started is still running.
2. Write down what is done, what is verified, what is not, and the next step. Use the task list the work already has, or say it in your reply.
3. Do not commit or push unless the user asked for that.

## Report your decision

When a notice asks for a decision, include one block in your reply, with the notice ID from that notice:

```hagi-quota-decision
{"notice":"q-1a2b3c4d","decision":"slow","reason":"Two files are left to edit; skipping the optional refactor."}
```

- `decision` is `continue`, `slow`, `wrapUp` or `suspend`.
- `reason` is one short sentence.
- Use each notice ID once, and only for a notice sent to this session.
- A block that is not valid JSON, or has an unknown decision, is recorded as failed.

## Sprints and child sessions

A sprint command may state a maximum number of parallel child sessions and a quota floor, together with a `quota-sprint` value. Put that value in the user metadata of every child you create for the sprint, at creation time: `--metadata quota-sprint=<value>` on `hagi chat create` or `hagi proposal create`. Do not create sprint children with `hagi hagitask create`, which adds metadata only after the session exists. HagiCode refuses a marked child when the sprint has ended, the floor is reached or the maximum is in use. When a child is refused, do not create it without the mark; carry on in this session.
