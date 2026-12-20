---
name: monospecs
description: Use when the user wants to initialize, inspect, validate or change a project's MonoSpecs configuration (the `.hagicode/monospecs.yaml` file that lists the managed child repositories of a monorepo) or a repository's `.hagicode/project.yaml` (project name, icon, `skillKits`). Covers initializing the file, adding repositories from URLs, reordering repositories by recent activity with `ui.collapseToMore`, setting a repository's `metadata.workflow` label, and declaring Skill Kits. Triggers on monospecs, monospec, project.yaml, skillKits, 仓库清单, 添加仓库, 初始化 monospecs, 重排仓库, 声明技能套件, collapseToMore.
---

# MonoSpecs

`.hagicode/monospecs.yaml` at the project root is the source of truth for which child repositories the project manages: where they are cloned, their order, display names, tags and display metadata. Each repository may also have its own `.hagicode/project.yaml` with a `name`, an `icon` and the `skillKits` that sessions working there load.

**Edit both files with the `hagi` command, never by hand.** `hagi monospecs ...` and `hagi project-file ...` work on the files directly, need no backend, validate the whole file before they write, keep every comment, key and quoting you did not touch, and write nothing when the result would be invalid. The command reference, the rules each file must meet and the exit codes are in the built-in `hagi` skill, `references/project-files.md`; read it before the first write. Do not restate them here.

| The user wants | Run |
| --- | --- |
| See what is configured | `hagi monospecs show --json`, `hagi project-file show --root repos/<name> --json` |
| Check a file | `hagi monospecs validate`, `hagi project-file validate --root repos/<name>` (exit `30` is an error) |
| Create the file | `hagi monospecs init` |
| Add repositories from URLs | `hagi monospecs add <url...>` (does not clone) |
| Change one entry, set the workflow label, collapse it | `hagi monospecs set <path> ...` |
| Remove an entry | `hagi monospecs remove <path>` (the checkout stays) |
| Make the backend read the saved `monospecs.yaml` (refresh its cache) | `hagi project monospecs reload --id <project-id>` (see "Refresh the backend cache") |
| Reorder by activity | `hagi monospecs activity --json`, then `reorder` and `set --collapse-to-more` (see below) |
| Declare Skill Kits, name or icon of a repository | `hagi project-file set --root repos/<name> ...` |
| Review which Skill Kits a repository should bind, and bind them | load the `repo-kit-binding` skill (Core Skill Kit); it scans the repository, proposes Kits and applies them after confirmation |

Use `--dry-run` first when unsure.

## Rules

- **A committed `url` is the public GitHub URL (`https://github.com/<owner>/<repo>.git`).** A private mirror or LAN address never goes into `monospecs.yaml`; the commands refuse it. A mirror is reached only through the git-ignored `.hagicode/monospecs.local.yaml` (`urlPrefixRewrite`), which you never copy into the committed file and which `hagi` only reads. When only a mirror URL exists, convert it to the matching GitHub URL (check with `gh api repos/<owner>/<repo>`) and stop to ask if no GitHub repository exists. A LAN URL already in the file is a defect to report or fix, not a convention to copy.
- **The workflow form is read-only unless the user asks.** It names how the user works with the repository's Git; its meaning and the valid names are in the `repo-workflow` skill. Sessions follow the `workflow` setting of the `hagicode-extend` Kit in the repository's own `.hagicode/project.yaml`; set it with `hagi project-file set --root repos/<name> --add-skill-kit hagicode-extend --kit-setting hagicode-extend:workflow=<name>`. The older `metadata.workflow` label (`hagi monospecs set <path> --workflow <name>`) is kept in step on request. Both commands refuse any other name.
- **Stay inside the project root.** Repositories under `repos/` are read-only reference material for these edits: change the two files only through `hagi`, and never create, change or delete files inside a checkout. Reading its Git state is fine.
- **Do not commit, push or publish unless the user asks.** Before any commit in a MonoSpecs repository, check its workflow form (the `hagicode-extend` setting in its `project.yaml`) with `repo-workflow`.
- **Do not guess.** If a value (the repository name from a URL, the path) cannot be inferred reliably, stop and ask. Keep the edit minimal; do not sort or reformat entries you were not asked to touch.
- **Adding an entry does not clone it.** Tell the user the clone step (`node scripts/clone-repos.mjs` in the monorepo, or `hagi project monospecs clone`), or run it only when asked.

## Refresh the backend cache

`hagi monospecs ...` writes the file and nothing else. The backend keeps its own copy of the MonoSpecs configuration and the Git state of each repository, so after a successful change to `.hagicode/monospecs.yaml` (`init`, `add`, `set`, `remove`, reorder, `collapseToMore`, workflow label) refresh it:

```bash
hagi project list --json                              # find the id of the project whose root is this monorepo
hagi project monospecs reload --id <project-id>       # reread monospecs.yaml on the backend host and refresh Git state
```

- The output heading is `MonoSpecs configuration reloaded.`. `reload` writes no file, runs no commit and changes no repository.
- It needs a reachable backend (`--base-url`, `HAGI_API_BASE_URL` or the local config file). When none is reachable, report that the reload did not run and that the file is already saved; do not edit the file to work around it.
- Skip it after `--dry-run`, after a refused write (exit `30`), and when only a repository's `.hagicode/project.yaml` changed (`hagi project-file`), because `reload` rereads `monospecs.yaml` only.
- If `project list` shows more than one project for this monorepo, ask the user which id to use instead of guessing.

## Reorder by activity

Reorder to put frequently or recently used repositories first and collapse long-inactive ones. Write only after the user explicitly confirms the preview.

1. `hagi monospecs activity --json` gives, for each cloned repository, the last commit time, commits in the last 30 days, uncommitted files and unpushed commits. A repository that is not cloned has no evidence; leave it where it is.
2. Active repositories first with `collapseToMore` false; long-inactive ones later with `collapseToMore` true. Keep fewer than 10 non-collapsed; when more qualify, keep the most active and put the rest in More.
3. When activity cannot be read, keep the relative order and the existing values.
4. Show a preview: the evidence per repository, its proposed position and its `collapseToMore` value, then wait for an explicit yes.
5. After confirmation run `hagi monospecs reorder <paths...>` (the listed repositories move to the front, the rest keep their order) and `hagi monospecs set <path> --collapse-to-more true|false` for each change. Without confirmation, or after a refused change, write nothing.
