---
name: release-notes
description: >
  Write release notes and changelog entries from commits, pull requests and issues: choose the audience, group changes by user impact, flag breaking changes with migration steps, exclude internal noise, and keep a neutral tone. Use when preparing a version's release notes, a CHANGELOG section, an upgrade guide, or a summary of what changed since the last tag.
  Triggers: release notes, changelog, change log, what's new, release summary, upgrade notes, migration guide, 发布说明, 更新日志, 变更日志, 版本说明, 升级说明, 破坏性变更.
---

# Release notes

Release notes tell a reader what changed in a version and what they must do about it. They are written for users of the product, not for the people who wrote the commits. This skill covers gathering the changes, deciding what the reader needs to see, grouping and ordering entries, marking breaking changes with migration steps, and checking the result against the source history. The commit log is evidence, not the text of the notes.

## When to use

- Preparing notes for a new version or pre-release.
- Writing a CHANGELOG section from merged pull requests.
- Summarizing changes since the last tag for a team or a customer.
- Writing an upgrade or migration guide for a breaking release.

## Core principles

1. Write for the reader's decision: "Do I need to upgrade?", "Will my setup break?", "What is new that I can use?" Every entry should help answer one of these.
2. Describe the user-visible effect, not the code change. "Exports now include the header row" beats "refactor export module".
3. Put breaking changes first and make them impossible to miss. Each one states what changed, who is affected, and the exact migration step.
4. Leave out internal changes that do not affect users: test-only changes, CI tweaks, dependency bumps with no behavior change, formatting. Keep security fixes, even when brief, and describe them without exploit detail.
5. Keep entries neutral and factual. Avoid superlatives and promises ("blazing fast", "will never fail"). State measured results only with their source.
6. Credit contributors and link to the pull request or issue, if the project does that, for each entry the reader may want to follow up.
7. Never invent a change. An entry must trace to a merged change or a documented decision.

## Workflow

1. **Set the scope.** Identify the version, the previous release tag or date, and the release channel (stable, beta, patch). Confirm the commit range with `git log` between the two tags, and include merges and squash commits as they appear.
2. **Gather changes.** List the merged pull requests and their titles, labels and linked issues. Read the description of each one that changes behavior. Commit messages alone are often too terse.
3. **Classify.** Put each change into a category: added, changed, deprecated, removed, fixed, security, and breaking. Mark a change as breaking only when existing users must act or may fail.
4. **Filter.** Remove internal-only changes. Keep a note of what you removed so a reviewer can object.
5. **Rewrite each entry.** One sentence, in the reader's terms, with the affected feature named. Start with the verb or the feature name, and use the same tense throughout.
6. **Write migration notes.** For each breaking change, give the old behavior, the new behavior and the steps to move, with a command or config example where it helps.
7. **Order.** Breaking changes first, then security fixes, then new features, then changes and fixes. Within a group, order by user impact.
8. **Verify.** Check each entry against its pull request or commit. Check version numbers, option names, file names and commands exactly.

## Checklist

- [ ] The version, date, and commit range are stated
- [ ] Every entry traces to a merged change
- [ ] Entries describe user-visible effects in plain language
- [ ] Breaking changes are first, marked, and have migration steps
- [ ] Internal-only changes are removed or grouped under a minor heading
- [ ] Security fixes are included without exploit detail
- [ ] Names of options, commands, packages and files match the source exactly
- [ ] Contributor and issue references are present where the project uses them

## Common pitfalls

- Pasting commit subjects unedited, which exposes internal jargon and ticket noise.
- Missing a breaking change hidden inside a "refactor" or "improvement" entry.
- Listing a deprecation as a removal, or the reverse.
- Writing "improved performance" with no measure, or with a measure taken from a different setup.
- Forgetting changes merged after the tag, or reverting ones that landed on a release branch only.
- Mixing channels: a beta-only feature listed as stable.
- Migration steps that assume the reader's environment; state the prerequisites.

## Tone and format

- Plain, past or present tense used consistently; "Added", "Changed", "Fixed" headings are a common convention (the Keep a Changelog style).
- Short bullets, one change per bullet, with a link in parentheses where the project uses links.
- No marketing adjectives, no emoji unless the project already uses them.
- Use the project's version numbering scheme as it is defined; check the project's versioning policy before labelling a release as major, minor or patch.

## Output format

```
## <version> - <date>

### Breaking changes
- <what changed>. Affects <who>. Migration: <steps>.

### Security
- <fix>.

### Added / Changed / Fixed / Deprecated / Removed
- <entry> (<link>)
```

Finish with a list of changes you excluded as internal and any entry that needs confirmation from the owner.
