---
name: technical-writing
description: >
  Plan, structure and review technical documentation such as READMEs, how-to guides, tutorials, reference pages, architecture explanations, runbooks and API docs.
  Use when the user asks to write, rewrite, outline or review docs, a README, a getting started guide, release notes, an API reference or a troubleshooting page.
  Triggers include technical documentation, write docs, improve README, how-to guide, reference page, tutorial, 写文档, 技术文档, 使用说明, 重写 README, 排查指南.
---

# Technical Writing

Purpose: produce documentation that a specific reader can use to finish a specific task. Decide who reads it and what they must do afterwards before writing a single sentence. Most weak docs fail because they mix kinds of content or assume knowledge the reader does not have.

## When to use

- Writing or restructuring a README, a setup guide, a how-to, an API reference or a runbook.
- Reviewing existing docs for gaps, wrong steps or unclear order.
- Turning a feature, a design or a commit history into user-facing docs.
- Not for marketing copy, slide narrative (use `slide-storytelling`) or Word layout (use `docx`).

## Core principles

- One document, one kind. Separate tutorials (learning by doing), how-to guides (solving a task), reference (facts to look up) and explanation (why it works this way). Mixing them is the most common failure.
- Write for one reader. State the assumed background at the top: language, tools already installed, role.
- Task-based structure. Headings name what the reader wants to do ("Rotate an API key"), not internal parts ("Key management module").
- Every instruction must be checkable. If a step says "configure the service", the next line must say exactly what to set, and what success looks like.
- Show real output. Include the command, the expected result and the common error, copied from an actual run.
- Keep the text true. Each claim about behavior, default values, versions or limits should trace to code, a test or a run. If you cannot check it, mark it as unverified instead of writing it as fact.

## Workflow

1. Define the reader and the outcome in one sentence: "A backend developer can run the service locally and send one request within 15 minutes."
2. Pick the document kind from the table below. If the request spans kinds, write separate documents and link them.
3. Gather facts: run the commands yourself in a clean environment, read the source for defaults, note versions.
4. Draft the outline first (headings only), then review the outline against the reader's task order.
5. Write the body: short sentences, one action per numbered step, examples before edge cases.
6. Run the review checklist below, then test every command once more.

| Kind | Reader is | Shape | Typical title |
| --- | --- | --- | --- |
| Tutorial | Beginner who wants to learn | Ordered lessons, one working result | "Build your first ..." |
| How-to | Someone with a goal | Prerequisites, numbered steps, verify, troubleshoot | "Rotate credentials" |
| Reference | Someone checking a fact | Consistent entries, tables, no narrative | "Configuration options" |
| Explanation | Someone who wants the model | Prose, diagrams, trade-offs, history | "How scheduling works" |

## README structure

A README answers four questions in order: what is it, why use it, how do I start, where do I go next.

```markdown
# Project name

One sentence on what it does for whom.

## Quick start
Prerequisites (exact versions), install, first run, expected output.

## Usage
The two or three most common tasks, each with a command and output.

## Configuration
Link to the reference page, list only the options needed to start.

## Development
How to build, test and lint. Commands only, in a code block.

## Links
Full docs, changelog, contributing guide, license.
```

- Put the working quick start above the fold. Move history, badges and long feature lists below it.
- Do not duplicate the full reference in the README; link to it.

## Writing the steps

- Start each step with a verb: "Create", "Run", "Open".
- One command per code block when the reader must copy it. Use the language tag so it is highlighted.
- After a risky step (deleting, overwriting, paying), say what it changes and how to undo it.
- Name UI elements exactly as they appear on screen, in bold, and keep the same name everywhere.
- Give the expected result after important steps: "You should see `Listening on :8080`."

```bash
# 1. Start the database container
docker compose up -d db

# Expected: the db service shows "running" in:
docker compose ps
```

## Reference entries

- Same fields for every entry: name, type, default, allowed values, description, example.
- State units and limits: "timeout in seconds, default 30, maximum 300".
- Generate reference from source where possible (docstrings, OpenAPI, JSDoc) and review the output by hand.

## Style

- Plain words. Prefer "use" to "utilize", "to" to "in order to".
- Present tense, active voice, second person ("you").
- Define an acronym on first use, then keep it consistent. Use one term for one thing.
- Avoid "simply", "just", "easily"; they judge the reader.
- Sentence case for headings. Keep heading depth to three levels.
- Use lists for parallel items and tables for comparisons of three or more attributes.
- Keep code identifiers in backticks exactly as they appear in the code.

## Review checklist

- [ ] The document states its reader and prerequisites.
- [ ] It is one kind (tutorial, how-to, reference or explanation), or the kinds are split.
- [ ] Every step was executed on a clean setup, and the expected output is shown.
- [ ] Every version, default and limit was checked against source or a run.
- [ ] Headings describe tasks or facts the reader looks for.
- [ ] Links resolve and point at the right version of the docs.
- [ ] Errors a reader will hit are listed with the fix.
- [ ] No internal names, private hosts or secrets appear in examples; use placeholders such as `<your-api-key>`.
- [ ] Code samples compile or run as written, or are labeled as fragments.

## Common pitfalls

- Writing from memory of the code instead of running it. Versions and defaults drift.
- A "getting started" page that starts with architecture.
- Examples that rely on an undocumented environment variable or file.
- Mixed tenses and pronouns that change referents within one step.
- Screenshots of terminal output that cannot be copied or searched; prefer text blocks.
- Docs that describe the planned behavior instead of the shipped behavior. Label planned features clearly or leave them out.
- Long pages with no summary at the top. Add a two-sentence summary and a list of what the page covers.
