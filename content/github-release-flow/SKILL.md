---
name: github-release-flow
description: >
  Plan and run a Git and GitHub release: Conventional Commits, SemVer version decisions, release notes
  drafted from merged pull requests, annotated tags, building and attaching artifacts, publishing packages,
  changelog updates and rollback. Use when the user asks how to cut a release, choose a version number,
  write release notes, tag a commit, attach build outputs, publish a package, or undo a bad release.
  Draft-first, with a human confirmation before anything is published.
---

# GitHub release flow

## Purpose

Turn merged work into a versioned, verifiable release with a clear history and a way back. This skill is generic: it describes the steps and the gates, and leaves the names of your repositories, registries and hosting to the project. Check the current GitHub CLI and registry documentation for exact flags.

## When to use

- Preparing the next version of a repository that publishes tags, release pages, binaries or packages.
- Deciding whether the next change is a patch, minor or major release.
- Writing or reviewing release notes and the changelog.
- Rolling back, yanking or superseding a release that is already out.

## Core principles

1. **Draft first, publish last.** Create a draft release, review it, attach artifacts, then publish. A draft can be edited or deleted; a published tag is hard to change without confusing consumers.
2. **A human confirms the publish step.** Build, test and draft may run automatically. Making a tag public, pushing packages and announcing a release need an explicit go-ahead.
3. **Tags are immutable.** Never move or delete a tag that was published. Fix forward with a new version.
4. **Version from the history, not from memory.** Derive the bump from commit types and breaking-change markers since the last tag.
5. **Build once, publish the same bytes.** Artifacts are built from the tagged commit and checked (checksums) before upload; do not rebuild for publishing.

## Workflow

1. **Freeze the scope.** Confirm the default branch is green and that no unmerged change is expected in this release.
2. **Find the last release**: `git describe --tags --abbrev=0`, and list commits since it: `git log <last-tag>..HEAD --oneline`.
3. **Choose the version** with the table below.
4. **Draft the notes** from merged pull requests and Conventional Commit subjects, grouped by type (features, fixes, breaking changes, other). Credit contributors from PR authors. Keep one line per user-visible change.
5. **Update the changelog and version file** in a pull request. Merge it through normal review.
6. **Create the draft** on the tagged commit, without publishing it:
   ```bash
   gh release create v1.4.0 --draft --target <commit-sha> \
     --title "v1.4.0" --notes-file release-notes.md
   ```
7. **Build artifacts from that commit**, generate checksums, and attach them: `gh release upload v1.4.0 dist/* --clobber` (use `--clobber` only when re-uploading the same build).
8. **Verify** each artifact on a clean machine or container: install, run the smoke command, check the version it reports.
9. **Get confirmation**, then publish: `gh release edit v1.4.0 --draft=false`. Publish packages to their registries after the release exists, using the registry's current trusted-publishing or token method.
10. **Announce and monitor** the first hours: installation reports, issues labelled with the version.

## Choosing the version (SemVer)

| Change since last release | Bump | Example |
| --- | --- | --- |
| Breaking change to a public API, CLI flag, file format or config key | Major | 1.4.2 to 2.0.0 |
| New backwards-compatible feature | Minor | 1.4.2 to 1.5.0 |
| Backwards-compatible fix only | Patch | 1.4.2 to 1.4.3 |
| Pre-release for testing | Pre-release suffix | 2.0.0-rc.1 |

- Before 1.0.0, many projects treat minor bumps as breaking; state the policy in the project's README or changelog.
- A `feat!:` commit type or a `BREAKING CHANGE:` footer in a Conventional Commit means major.
- Two different interpretations of a change are a question for the maintainer, not a decision to make silently.

## Conventional Commits

- Format: `type(scope): summary`, with types such as `feat`, `fix`, `docs`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`.
- Put the breaking marker in the header (`feat(api)!: drop v1 endpoints`) or in a footer.
- Squash-merge pull requests with a title that follows the same format, so the release notes can be built from titles.

## Tags

- Use annotated tags for releases: `git tag -a v1.4.0 -m "v1.4.0"`, then `git push origin v1.4.0`.
- Use one prefix consistently (`v1.4.0`), and do not reuse a tag name for another commit.
- Sign tags if the project has a signing setup, and verify with `git tag -v`.

## Rollback and recovery

- **Bad draft**: delete the draft release (`gh release delete v1.4.0`) and fix the commit; the tag can be recreated only if it was never pushed.
- **Bad published release, still the latest**: publish `v1.4.1` with the fix; mark the bad release as a pre-release or add a warning to its notes. Do not delete the tag.
- **Bad package version**: most registries do not allow reuse of a version. Deprecate or yank it where supported, and publish a new version.
- **Leaked secret in an artifact**: revoke the secret first, then remove the artifact, then follow the `secrets-hygiene` steps.

## Checklist

- [ ] Default branch green; no open blocker for this release.
- [ ] Version chosen from commits since the last tag, and the reason is written down.
- [ ] Changelog and notes reviewed by a human.
- [ ] Tag is annotated and points at the commit that was built.
- [ ] Artifacts built from that commit, with checksums.
- [ ] Smoke test passed on a clean environment.
- [ ] Explicit confirmation obtained before publishing.
- [ ] Rollback path written down before publishing.

## Common pitfalls

- Creating the tag before the changelog merge, so the tag points at the wrong commit.
- Rebuilding artifacts at publish time, which can produce different bytes from the tested ones.
- Auto-generated notes that list merge commits or bot pull requests without a useful summary.
- Publishing a draft to a branch or tag that a deployment job watches, which starts a deploy before anyone checks.
- Using a long-lived publishing token that a workflow can read in pull request builds.
- Forgetting pre-release markers, so a release candidate becomes "latest" for every user.

## Notes

Check the current `gh release` options and the release automation features of your hosting platform before relying on a flag you have not used recently.
