---
name: repo-kit-binding
description: "Use when the user wants a repository reviewed for which Skill Kits it should be bound to, or wants to add, change or clean up the `skillKits` list of a repository's `.hagicode/project.yaml`: scan what the repository is for (README, AGENTS.md, folders, file types, MonoSpecs tags and description), compare it with the available Skill Kits, propose the missing bindings (for example Marketing for an operations or promotion repository), and apply them after the user confirms. Also use when a repository has no `project.yaml` or no `skillKits` and sessions there lack the skills the work needs. Triggers on 绑定 Kit, 绑定技能套件, Kit 绑定, 推荐技能套件, 审阅仓库, 该绑定哪些 Kit, 补全 skillKits, 更新 project.yaml, bind skill kit, recommend skill kits, review repository kits, which kit, skillKits, project.yaml."
---

# Repository Kit binding

A repository **binds** a Skill Kit by listing its id under `skillKits` in its own `.hagicode/project.yaml`. A bound Kit loads for every session that selects the repository, whatever the prompt says:

```yaml
skillKits:
  - marketing
  - hagicode-extend: { workflow: local-hub-source }
```

Kits for languages and file formats (`dotnet`, `typescript`, `python`, `devops`, `documents` and so on) load by themselves from the repository's files. Kits for a role or a way of working (`marketing`, `writer`, `research`, `product-management`, `security`, `localization`, `game-design`, `design-languages` and similar) have no distinctive files, so a session loads them only when the prompt happens to match. A repository that is, say, a promotion or operations workspace gets them reliably only when it binds them. This skill finds those gaps, proposes the bindings with evidence, and writes them after the user confirms.

The command rules and exit codes are in the built-in `hagi` skill, `references/project-files.md`; the `monospecs` skill covers the file as a whole. Do not restate them.

## Run mode

Steps 2 to 5 only read, but they run `hagi` and `git` through Bash, and a Readonly session blocks Bash. If you cannot run them, say so in one sentence and ask the user to either switch the session to Edit mode or allow the read-only commands (`hagi skills kit list`, `hagi skills kit get`, `hagi project-file show`, `git ls-files`). Then stop: do not guess Kit ids, and do not give a table built from memory. The review itself writes nothing, so Edit mode does not change what you may do before the user confirms in step 6.

## Steps

1. **Scope.** Use the repositories the user selected for the session; without a selection, ask which ones. Never sweep every repository under `repos/` on your own. Writing `project.yaml` is an edit, so each repository must be writable; ask once for any missing grant.
2. **Read what is bound now**, per repository: `hagi project-file show --root <repo> --json`. Note a missing file, an empty `skillKits`, and the Kits already listed.
3. **List the available Kits**: `hagi skills kit list --json` and keep the entries whose `kind` is `builtIn` (the Core Kit `default` loads for everyone, and `scan` and `custom` Kits are personal skill sets that do not load from a repository declaration). Read a candidate's skills with `hagi skills kit get --kit <id> --json`. Propose only ids this list returns: `hagi project-file set` does not check ids, so an invented id would be written and silently do nothing. When the backend cannot be reached, say so and stop; never guess an id.
4. **Scan the repository for its purpose**, read-only and cheap: the `README` and `AGENTS.md` headings and first paragraphs, the top-level folders and a few names inside them, the file-type mix (`git -C <repo> ls-files` counted by extension), and, for a MonoSpecs repository, its entry in `.hagicode/monospecs.yaml` (`displayName`, `tags`, `metadata.github.description` and `topics`). Do not read secrets, `.env`, or build output, and do not copy repository text into the file you write.
5. **Match purpose to Kits.** Propose a Kit only with at least two independent pieces of evidence (for example a `campaigns/` folder and a README about launch posts for `marketing`). Skip the Kits whose files already load them automatically, unless the repository mixes several kinds of work and the file signal is weak. Keep the list short: at most 3 Kits proposed per repository, because every bound Kit uses part of the session's skill budget. Also mention a bound Kit that no longer fits as a suggested removal; never remove one on your own.
6. **Show a review table** before any write: repository, Kits now bound, proposed additions (and removals) with the evidence for each, and the Kit's main skills. Wait for the user's explicit yes, or the user's own list. Without it, write nothing.
7. **Apply** per confirmed repository, adding and removing only what was confirmed (`--dry-run` first when unsure):

   ```bash
   hagi project-file set --root <repo> --add-skill-kit marketing --add-skill-kit writer
   hagi project-file set --root <repo> --remove-skill-kit <id>
   ```

   Never use `--skill-kit` (it replaces the whole list and would drop `hagicode-extend` and its settings). The command creates a missing file, keeps other keys, settings and comments, and refuses an invalid value.
8. **Verify**: `hagi project-file validate --root <repo>` (exit `30` is an error) and `hagi project-file show --root <repo> --json`. Report each repository's final `skillKits`, and say that the change applies to sessions started afterwards.

## Rules

- Bind only for repositories the user selected, and only Kits the user confirmed.
- Never edit `project.yaml` by hand or with `sed`; use `hagi project-file`. A `hagi` that is missing, or a command that exits `2` or `30`: report the output and stop.
- Do not create, rename or edit a Skill Kit or a skill here. A Kit that does not exist is a finding to report, not something to invent.
- Leave the change uncommitted unless the user asks; before any commit follow the repository's workflow form with `repo-workflow`.
