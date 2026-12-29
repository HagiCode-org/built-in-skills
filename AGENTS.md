# AGENTS.md

Notes for coding agents working in `repos/built-in-skills`.

## Where to edit

- Skill content: `content/<slug>/`. Each skill folder is named by its slug and holds a `SKILL.md`.
- Lock entries: `content/built-in-skills.lock.json`. One entry per skill folder, with `slug`, `version`, `source`, `contentHash`.
- Bundle-level files: `content/.claude-plugin/plugin.json` and `content/.gitattributes`. Do not add other dot entries under `content/`; the release build ignores them, except the `content/.kits/` folder and the `content/.icons/` folder described below.
- Skill Kits: one folder per kit, `content/.kits/<kit-id>/`, holding `kit.json` (`schemaVersion` 1, `id`, `name`, ordered `skills` slugs, optional `icon`, optional `directive` string (text the server adds to the system message when a repository in the session declares the kit, at most 4000 characters), optional `tags` array of unique lowercase kebab-case strings such as `programming-language`, optional `match` object of prompt rules that let the server load the kit without a file signal) and, when `icon` is declared, `icon.avif`. The folder name equals the `id`. Icon spec and how to render one: `README.md`, "Kit icons". To add a kit, add one kit folder; no script or build change is needed. Skill folders stay flat under `content/`, and a skill may be in no kit or in several. The id `default` is reserved. No kit is required. Rules are in `README.md`, section "Skill Kits"; the kit finding kinds are in `README.md`, section "Updating a skill".
- Skill icons: one picture per skill, `content/.icons/<slug>.avif`, outside the skill folder so the content hash and upstream copies stay untouched. Same spec as a kit icon (256x256 AVIF, at most 30 KiB). The shared style, one `subject` and one `accent` per skill are in `art/skill-icons.json`. Render how and why: `README.md`, "Skill icons". Every skill folder needs one: `verify` does not report a missing picture, but `test_every_real_skill_has_an_icon` fails. An icon for a slug with no skill folder is `skill-icon-orphan`.
- The guide for agents is `repos/cli/skills/hagi/references/skills-and-kits.md`, part of the `hagi` skill; edit it in `repos/cli` when the kit or picture rules change (the `hagi` copy here follows through `sync-hagi`).
- How to create your own Skill Kit and where every kind of picture is stored (built-in kit, Core kit, built-in skill, scan kit, user skill): `README.md`, "Creating your own Skill Kit" and "Where pictures are stored". Keep those tables in step with `repos/hagicode-core` (`BuiltInSkillKitCatalog`, `ScanKitFilesStore`, `SkillIconFiles`) when a limit or a file name changes.
- Local patches of upstream copies: `patches/<slug>/` (`exclude.txt`, `local.patch`, `files/`), outside `content/`, so never published and never hashed. Format and rules: `README.md`, "Upstream tracking and updates".
- Maintenance tool: `scripts/built_in_skills.py`. Tests: `tests/test_built_in_skills.py`.

Nothing outside `content/` is publishable. Do not put this repository's scripts, tests or docs inside `content/`; a skill folder keeps its own scripts and references (for example `content/cro/scripts/`).

## Commands

```bash
python3 scripts/built_in_skills.py verify          # exit 1 and name each offending slug on drift or on a release package audit finding
python3 scripts/built_in_skills.py audit           # only the release package audit (credentials, secret files, runtime state)
python3 scripts/built_in_skills.py hash <slug>     # print the sha256 content hash of one skill folder
python3 scripts/built_in_skills.py sync-hagi --cli ../cli [--ref <commit>]   # recopy skills/hagi from a committed CLI ref and refresh its lock entry
python3 scripts/built_in_skills.py check-upstream [--strict]   # which upstream copies are behind (network, writes nothing)
python3 scripts/built_in_skills.py update <slug> --dry-run     # preview an upstream update; drop --dry-run to apply
python3 scripts/built_in_skills.py capture-patches <slug>      # record hand edits of an upstream copy in patches/<slug>/
python3 -m unittest discover -s tests -v           # tests for the tool and the real content
```

The tool is standard library only. `verify` and `audit` also import the release package audit from the Build Tools checkout `../hagibuild` (override with `--hagibuild <dir>` or `HAGIBUILD_DIR`), which needs PyYAML; without that checkout they exit 2 and never report a pass. `update` and `sync-hagi` also need it before they write (see Rules). `hash`, `check-upstream` and `capture-patches` need neither.

## Rules

- Lock hashes come from `hash <slug>`, not by hand. Run `verify` after any change under `content/`, including any change to a kit folder. `verify` must pass before a change is ready.
- The release build refuses a package that holds a credential, a secret file or runtime state, and `verify` runs that same check (`repos/hagibuild/pybuild/package_audit.py`, through `pybuild.built_in_skills.audit_bundle`). Do not copy its rules into this repository. A finding is named `lib/Resources/BuiltInSkills/<path>: <rule id>`. `update` and `sync-hagi` run the same audit on the staged copy before writing, so a finding stops them with nothing changed (and `--force` does not skip it); with no Build Tools checkout they stop too. Fix the file or the source; only when it is a reviewed false positive (guidance text, a placeholder) add an entry to `repos/hagibuild/deployment/package-audit-allowlist.yml`, in the Build Tools repository, never a bypass flag here.
- A byte change of any kind is drift, including CRLF. Do not normalise line endings in skill files.
- Do not change the hash rule, the lock format or the lock schema path. The schema lives in `repos/hagibuild/schemas/` and is shipped in release packages. The rule is also implemented in `repos/hagibuild/pybuild/built_in_skills.py`; the two must agree, and `tests/test_built_in_skills.py` pins a fixture hash to keep them in step.
- `hagi` is copied from `repos/cli/skills/hagi/` (`HagiCode-org/cli`, path `skills/hagi`). Do not edit `content/hagi/` here; edit `repos/cli/skills/hagi/` and commit. The CLI git hooks (`post-commit`, `post-merge`, `post-rewrite`) run `python3 scripts/built_in_skills.py sync-hagi --cli ../cli`, which recopies the folder and updates its lock entry from the committed ref (run it by hand when the hook did not fire). Do not commit its result unless the user asks.
- `visualise` comes from `HagiCode-org/skills-visualise`. Do not edit its files here without updating its lock entry from a committed ref in that repository. Do not edit or commit in `repos/skills-visualise` from this repository.
- A skill copied from another project needs its upstream license file in its folder (and a `NOTICE` file when upstream has one) and a row in `THIRD-PARTY-NOTICES.md`. When upstream has no license file, add a `LICENSE-NOTICE.md` instead and invent no copyright line. `tests/test_built_in_skills.py` fails when a lock source is missing from `THIRD-PARTY-NOTICES.md`.
- Upstream copies (lock `source.type` `github`, except `hagi`) are changed with `update`, not by hand. After a hand edit of one, run `capture-patches <slug>` so the edit survives the next update. `update` never commits.
- CI: `.gitea/workflows/sync-main.yml` (the only workflow here) pushes `main` to GitHub on each push to `main` and every 30 minutes. It is fast-forward only and never force-pushes; it needs the `GH_SYNC_TOKEN` secret. Do not change it unless the user asks.
- Do not commit or push unless the user asks.

See `README.md` for the layout, the hash rule and the update workflow.
