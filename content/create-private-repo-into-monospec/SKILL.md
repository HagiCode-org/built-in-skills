---
name: create-private-repo-into-monospec
description: "Use when the user asks to create a GitHub repository (private by default, or public with a license), add a README, clone it under repos/ of the current mono repository and register it in .hagicode/monospecs.yaml, or rename such a repo. Triggers - 创建私有仓库, 公开仓库, 许可证, 默认分支, 重命名仓库, Mono Spec, 加入 monospec, 根仓库, create private repo, public repo, license, MIT, Apache-2.0, default branch main, rename repo, monospecs. Complements the built-in monospecs skill, which only registers existing repositories through hagi monospecs and never creates or clones a repository."
metadata:
  version: 3
---
# Create a repo and register it in MonoSpecs

The built-in `monospecs` skill only registers repositories (through `hagi monospecs`) from URLs that already exist. This skill covers the whole chain: create the remote repository, seed a README, clone it under `repos/`, register it. Read the built-in `monospecs` skill first for the `hagi monospecs` commands and the rules for the file; do not restate them here.

"Mono Spec" in these requests means the local `.hagicode/monospecs.yaml` of the current mono repository, never an external spec repository. Do not search GitHub for a "spec" repo and do not clone one.

## Before you start: scope, name, visibility

1. The chain writes in three places: GitHub (remote), `<project-root>/repos/<name>` (clone) and `<project-root>/.hagicode/monospecs.yaml`. Check the writable scope before creating anything.
2. Ask for the write grant once, up front, before the remote is created: the mono root, plus the owner if it is outside the grant. Four sessions stopped for the write grant or the owner and could not finish until the user answered. If the mono root is still read-only after the answer, stop after the remote step, report exactly what is done and what is pending, and ask again. Do not claim completion.
3. Confirm the name before `gh repo create`. Propose one slug and wait for a yes. A session created a repo under a name it picked and the user rejected it.
4. Private is the default. Use `--public` only when the user says public, and then do the license step first.

## Resolve the target

- **Owner**: "this organization" means the owner shared by the existing child repositories in `monospecs.yaml` and the mono repository's own remote. Cross-check with `gh api user/orgs`. A misspelling where an owner would be (for example a typo of "private") is a typo; state the assumption.
- **Name**: GitHub names have no spaces. Use a slug that matches the naming style in `repos/` and `monospecs.yaml`. Keep the user's wording as `displayName`.
- **Duplicates**: run `gh repo view <owner>/<name>`, check close spellings with `gh repo list <owner>`, and check `monospecs.yaml` for the same `path` or `url`. A match means stop and ask.
- Confirm `gh auth status` works and the account can create repositories under the owner.

## Steps

1. `gh repo create <owner>/<name> --private --description "<short description>"` (or `--public` per the rule above).
2. Make `main` the default branch before the first commit: if the local branch is `master`, run `git branch -M main`. Seed the README in the user's language: a title, one line of purpose, a directory convention where relevant. Keep it short and invent no scope. Commit it as `docs: add README`. Follow the user's git-style skill for trailers; the Hagicode co-author trailer appears exactly once and no other co-author is added.
3. Push in the same run: `git push -u origin main`. Origin must have `main` at once (see Default branch).
4. Clone into `<project-root>/repos/<name>` using the GitHub HTTPS URL that goes into the yaml. Do not clone from or record a private mirror URL; if the machine has a `.hagicode/monospecs.local.yaml`, the clone script applies the rewrite itself.
5. Register the repository with `hagi monospecs add https://github.com/<owner>/<name>.git`, run from the mono root (or with `--root <project-root>`): never edit `.hagicode/monospecs.yaml` by hand. Pass what the entry needs in the same call: `--code <next free code>` (only if siblings use codes), `--icon <fitting icon path>`, `--tag` for each tag, `--workflow <form>` when the user named one, `--github-visibility <public|private>` (the real visibility), `--github-description`, `--github-homepage` and `--github-topic`, and `--collapse-to-more false`. The URL is always the public GitHub HTTPS URL; the command refuses a private mirror or LAN address, and a mirror is reached only through the git-ignored `.hagicode/monospecs.local.yaml` `urlPrefixRewrite`. The display name defaults to the repository name; pass `--display-name` for the user's wording. Mirror the extra keys the neighbours carry with `hagi monospecs set <path> ...` where an option exists, and check the result with `hagi monospecs show --json`. The command keeps comments and other entries.
6. Validate: `hagi monospecs validate` exits 0; every `path` and `url` is unique; the clone exists and contains the README; `git check-ignore -v repos/<name>` shows the rule (see Mono-root placement).
7. If the mono has a clone script (for example `scripts/clone-repos.mjs`) that reads the yaml, read it to confirm no extra registration is needed. Do not edit it unasked.

## Default branch

- The remote default branch is always `main`. Never push `master`. One session pushed `master` on a new private repo and the user corrected it: the remote follows local `main`, with no `master` on the remote. This supersedes the older line "check, do not assume main".
- If the remote already has another branch, such as `master`, report it and ask before deleting or renaming anything.
- Why the first push matters: a new repo whose origin has no `main` makes the next auto-commit run fail at `git pull --rebase`. Push the README commit in the create run.

## Public repos and license

- Ask the license before the first push: MIT, Apache-2.0, another the user names, or none. Do not pick MIT silently. One public repo got MIT without a question; in a later public repo the user changed MIT to Apache-2.0.
- Put the license text in `LICENSE`, and state the license name in one README line that matches it.
- For Apache-2.0 (unverified): add a `NOTICE` with the copyright holder, because the Apache text names no holder.
- Register the entry with the real visibility; a public repo is `visibility: public`.

## Rename (after creation, when the user asks)

Rename four things together, then verify:
1. GitHub: `gh repo rename <new> --repo <owner>/<old> --yes` (check `gh repo rename --help` first).
2. Local folder: `mv repos/<old> repos/<new>`.
3. Remote: `git -C repos/<new> remote set-url origin <new HTTPS url>`.
4. The monospecs entry: `path`, `url` and `displayName`. Then grep the old name in the mono's docs and index files.

Verify with `git -C repos/<new> remote -v` and a yaml parse. Visibility does not change. Do not leave any of the four on the old name.

## Mono-root placement

- Child repos are plain clones under `repos/`, listed in `monospecs.yaml`. `repos/` is git-ignored by the mono root. They are not submodules. The user corrected a suggestion to make a child a submodule; the hagicode mono is the model.
- Verify: `git ls-files -s | grep ^160000` prints nothing and there is no `.gitmodules`.
- If `repos/` is not ignored, report it; do not edit `.gitignore` unasked.
- If the user asks for a new mono root itself, the same rules apply: `.gitignore` lists `repos/`, children are plain clones, and the root gets its own `.hagicode/monospecs.yaml` (layout unverified).

## Report

State: the remote URL, visibility and license, the README commit and the push, the local clone path, the yaml entry (code, displayName, icon, tags), and whether `main` is the default branch on origin. List each assumption (owner, name slug, README language, license) with reason and impact. The change to `monospecs.yaml` stays uncommitted in the mono repository unless the user asked to commit.

## Do not

- Do not commit or push the mono repository unless asked.
- Do not make the repository public, or pick its license, unasked.
- Do not create the remote before the name and the write grant are confirmed.
- Do not push `master`.
- Do not search for or clone an external "spec" repo for "Mono Spec".
- Do not add collaborators, topics or branch protection unasked, and do not reorder or reformat existing `monospecs.yaml` entries.
