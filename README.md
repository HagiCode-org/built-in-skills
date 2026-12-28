# built-in-skills

Built-in skills that ship with the HagiCode server release.

Built-in skills are bundled with each server release. Clients cannot install, update, or remove them, so every change to this set goes through a release.

This repository is the only place the built-in skill content is maintained. The release build (`repos/hagibuild`) verifies it and packages it, and the server's local development configuration reads it directly.

## Layout

```
content/                          publishable content only
  <slug>/SKILL.md                 one folder per skill, named by its slug
  <slug>/...                      supporting files of that skill
  built-in-skills.lock.json       one lock entry per skill folder
  .kits/<kit-id>/kit.json         one folder per Skill Kit (see "Skill Kits")
  .icons/<slug>.avif              skill picture, one per skill folder (see "Skill icons")
  .claude-plugin/plugin.json      Claude Code plugin manifest (bundle-level)
  .gitattributes                  "* -text", so bytes are hashed as stored
patches/<slug>/                   local changes to upstream copies, outside content/
art/                              icon style and subjects, not publishable
scripts/built_in_skills.py        maintenance tool (standard library only)
tests/test_built_in_skills.py     tests for the tool
KITS.md                           Skill Kit catalog
THIRD-PARTY-NOTICES.md            sources and licenses of copied skills
```

Everything outside `content/` stays out of release packages. Only `content/` is the publishable unit.

Current skills: the 323 folders under `content/`, one per entry in `content/built-in-skills.lock.json` (`verify` checks that the two match). The kits and their members are listed in `KITS.md`.

## Skill Kits

A Skill Kit is a named, read-only set of built-in skills that the server release publishes. Each kit is one folder under `content/.kits/`, named by the kit id, and the folder holds `kit.json` and, when the kit declares an icon, `icon.avif` (see "Kit icons"):

```json
{
  "schemaVersion": 1,
  "id": "designer",
  "name": "Designer",
  "skills": ["impeccable", "frontend-design", "..."]
}
```

- `schemaVersion`: `1`.
- `id`: lowercase kebab-case (`^[a-z0-9]+(-[a-z0-9]+)*$`), at most 64 characters. It must equal the folder name.
- `name`: a non-empty display name.
- `icon`: optional, the fixed value `"icon.avif"`. See "Kit icons".
- `tags`: optional, a list of unique lowercase kebab-case strings characterizing the kit (for example `["programming-language"]`).
- `directive`: optional, a non-empty text of at most 4000 characters. The server adds it to the system message of a session when a repository in the session declares the kit in its own `.hagicode/project.yaml` (`skillKits`, a plain id or `id: { key: value }` with short settings), followed by a list of the declaring repositories and their settings, so the kit itself says when and why its skills must be read. Only a built-in kit's directive is used. The server adds the text as written, so state the trigger (which action), the skill to read, and what to do when the skill is not available.
- `match`: optional, prompt rules that let the server load the kit for a session without any file signal (kits for a role or a way of working, such as `writer` or `security`; language and file-format kits are matched by their files instead). An object with `terms` (single ASCII words or 2 to 4 Chinese characters, matched against the words of what the user typed), `phrases` (longer text matched as a substring, for example `"user story"` or `"用户故事"`), optional `notTerms` (any hit vetoes the kit) optional `scenarios` and `phases` (lowercase labels of the session's scenario key, such as `hagitask.research-investigation`, and proposal phase, such as `generate`; each list adds at most one hit, and only when the session carries that label) and `minHits` (1 to 10, default 2: how many distinct hits among `terms`, `phrases`, the scenario and the phase must be reached). Write both Chinese and English entries, all lowercase, and avoid generic words such as `design` or `prompt` that appear in unrelated work.
- `skills`: the ordered member slugs. Each slug must have a skill folder under `content/`.

The kit folder is the kit's isolated area. A kit exists exactly when its folder does, so adding a kit means adding one folder with its `kit.json`. No script, build or server change is needed. The kit folder never holds skill files: skill folders stay flat under `content/`, so no skill is copied, moved or hashed again.

Rules that `verify` enforces:

- the folder name equals the `id`, and the folder holds `kit.json` and nothing else except the `icon.avif` that `kit.json` declares;
- `kit.json` is valid JSON with `schemaVersion` 1;
- the `id` is valid and not the reserved id `default`, and no two kits share an id;
- the `name` is not empty;
- each member slug is listed once and has a skill folder under `content/`.

A skill may be in no kit or in several. The id `default` is reserved for the Core Skill Kit, a fixed read-only kit that every Hero loads and that is not a folder here; the server sets its members (`hagi`, `monospecs`, `create-private-repo-into-monospec`, `repo-kit-binding`, `systematic-debugging`, `verification-before-completion`, `brainstorming`, `writing-plans`, `test-driven-development`, `requesting-code-review`, `ponytail`, `ponytail-review`, `ponytail-audit`, `ponytail-debt`, `ponytail-gain`, `ponytail-help`, `visualise`, `impeccable`, `humanizer` and `quota-dispatch`). The Designer kit currently lists `impeccable`, `frontend-design`, `web-design-guidelines`, `emil-design-eng`, `theme-factory`, `visualise` and `epic-infographics`. The Frontend kit lists `vercel-react-best-practices`, `vercel-composition-patterns`, `vercel-react-view-transitions`, `vercel-react-native-skills`, `web-design-guidelines`, `webapp-testing`, `accessibility-wcag`, `tailwind-shadcn`, `vue-best-practices`, `vue-debug-guides` and `vue-testing-best-practices`; `web-design-guidelines` is in both kits. The `hagicode-extend` kit (HagiCode Extend) lists `repo-workflow` and carries the `directive` that makes an agent read it before it edits, commits or pushes; each repository declares the kit in its own `.hagicode/project.yaml` `skillKits` with its `workflow` setting (`- hagicode-extend: { workflow: local-hub-source }`) instead of every Hero loading the skill. The `writer` kit carries a `directive` that makes the AI-tone pass (`chinese-writing-style` for Chinese, `humanizer` for English) mandatory for every document (not for direct chat output) in a session whose repositories declare the kit; without a declaration the same rule comes from the skills themselves (`chinese-writing-style`, and the "When to run it" and "Chinese text" sections of the core skill `humanizer`). The other kits are `writer`, `localization`, `marketing`, `research`, `product-management`, `documents`, `spreadsheet`, `presentation`, `design-languages`, `mobile`, `video-motion`, `game-design`, `dotnet`, `rust`, `typescript`, `python`, `go`, `lua`, `unity`, `godot`, `game-modding`, `testing-qa`, `automation`, `devops`, `security`, `agent-builder`, `backend-design`, `cpp`, `dart`, `elixir`, `java`, `kotlin`, `php`, `r`, `ruby`, `scala`, `shader-gpu`, `solidity`, `sql`, `swift` and `zig`; their members are in each `kit.json` and the catalog notes are in `KITS.md`. No kit is required: a bundle without `.kits/` verifies.

A kit can only list skills that already have a folder under `content/`. Skills that could not be included (no usable license) are listed in `KITS.md`.

Kit folders are not skills: they are dot-prefixed, so they have no lock entry and no content hash.

### Kit icons

A kit may carry an icon so that it is easy to recognise in the client. The server passes the file to the web client unchanged, so the client draws no icon of its own.

- `kit.json` declares `"icon": "icon.avif"` and the kit folder holds that file. The name is fixed. An `icon.avif` that `kit.json` does not declare is an unexpected entry.
- The file is a square 256x256 AVIF of at most 30 KiB. `verify` reports `kit-icon-missing` (declared, no file) and `kit-icon-invalid` (wrong name, not an AVIF, wrong size or too heavy).
- Icons are drawn by the Codex CLI's built-in image tool. The shared style and one `subject` and `accent` per kit are in `art/kit-icons.json`; `art/` is not publishable and is never packaged. Render with the `monospec-repo-icons` skill's `render-icons.mjs --manifest art/kit-icons.json --out <dir>`, look at every result, then copy `<dir>/<kit-id>.avif` to `content/.kits/<kit-id>/icon.avif` and add the `icon` line to `kit.json`. Re-render with `--force` only for the icon that is wrong; a style change means re-rendering all of them.

- The Core Skill Kit (`default`) is not a folder here, so its icon is not in `content/`. `art/kit-icons.json` holds its subject under the key `default`, and the rendered AVIF ships inside the server as `repos/hagicode-core/src/PCode.Application/Resources/core-kit-icon.avif` (embedded resource, served on the Core kit by `SkillKitService`). To redraw it, render that key and replace that file.

### Skill icons

Every built-in skill carries a picture, so it is easy to recognise in the client's skill lists, previews and the Hero loadout. The server passes the file to the web client unchanged, so the client draws no picture of its own, and if a picture cannot be used the client shows the first letters of the skill's name.

- The picture is `content/.icons/<slug>.avif`, one file per skill, next to the skill folders. It lives **outside** the skill folder on purpose: the folder's content hash, the byte-for-byte upstream copies and the files an agent loads stay as they are, and adding or redrawing a picture never needs a lock update.
- The file is a square 256x256 AVIF of at most 30 KiB, the same spec as a kit icon. `verify` reports `skill-icon-invalid` (not a file named `<slug>.avif`, not an AVIF, wrong size or too heavy) and `skill-icon-orphan` (the slug has no skill folder under `content/`). `verify` does not report a missing picture, but the test `test_every_real_skill_has_an_icon` in `tests/test_built_in_skills.py` fails when a skill folder has no picture, so every skill in this repository needs one.
- `.icons/` is dot-prefixed, so it is never read as a skill and has no lock entry. The release build copies its files to `Resources/BuiltInSkills/.icons/`.
- Pictures are drawn by the Codex CLI's built-in image tool. The shared style and one `subject` per skill are in `art/skill-icons.json`; the `accent` of a skill is the accent of the first kit that lists it in `art/kit-icons.json`, so a skill matches its kit, and a skill in no kit uses a neutral grey-blue. `art/` is not publishable and is never packaged. Render with the `monospec-repo-icons` skill's `render-icons.mjs --manifest art/skill-icons.json --out <dir>`, look at every result, then copy `<dir>/<slug>.avif` to `content/.icons/<slug>.avif`. Re-render with `--force` and `--only <slug>` for the picture that is wrong; a style change means re-rendering all of them.
- To add a skill, add its `subject` and `accent` to `art/skill-icons.json`, render that one slug and copy the picture to `content/.icons/`. A skill folder added without a picture still passes `verify`, but the tests fail until the picture is there.

Pictures for skills a user adds are not built in. A user skill shows an `icon.avif`, `icon.webp`, `icon.png`, `icon.svg` or `icon.jpg` (at most 128 KiB) that the user puts in the skill folder; the server reads it, nothing is packaged.

### Planning directions

The `planning-directions` kit holds the proposal planning directions. The server reads the kit at proposal generation and inlines each enabled direction's instructions into the `openspec-v1` new, explore and ff prompts; the direction's instructions are in `references/zh-CN.md` for Chinese runs and in `SKILL.md` otherwise. Hero bindings and the skill availability switch do not affect these skills.

Each direction folder `content/planning-<id>/` holds:

- `SKILL.md`: frontmatter and the English instructions.
- `references/zh-CN.md`: the Chinese instructions, no frontmatter.
- `planning-direction.json`: `schemaVersion` 1, `id` (equal to the folder suffix), `defaultEnabled` (boolean), `seed` (`on`, `off` or `when-built-in-skills`: the default value of a new defaults store), `accent` (a colour name the Web maps to fixed classes), `previews` (object with `proposal` and/or `design`, each `markdown`, `mermaid` or `ascii`; a side that is missing has no preview), `supersedes` (direction ids this one replaces while it is enabled), `includes` (shared skill slugs whose rule block this direction contains).
- `locales/<locale>.json`: one file per each of the 10 locales (`de-DE`, `en-US`, `es-ES`, `fr-FR`, `ja-JP`, `ko-KR`, `pt-BR`, `ru-RU`, `zh-CN`, `zh-Hant`): `label`, `description`, `outcome`, `example`, `artifacts`, and `proposalPreview` / `designPreview` (`title`, `summary`, `snippet`) only where the metadata declares that preview.

The order of the `skills` list in `kit.json` is the order in the interface. A shared rule block is written once in `planning-mermaid-rules` and placed in a direction with a marker line `<!-- include: planning-mermaid-rules -->` where the block was; the server replaces the marker with the rule block, and a second marker for the same rule in one render is removed with the blank line after it. A marker must correspond one to one with `includes`.

To add a direction:

1. Create `content/planning-<id>/` with `SKILL.md`, `references/zh-CN.md`, `planning-direction.json` and the 10 locale files. Set `defaultEnabled` to `false`: a new direction that is on by default would add its block to every proposal prompt of users who have not chosen it. The Web and the defaults store take the new direction from the catalog, so a new id does not need a code change.
2. Add the slug to the `skills` list of `content/.kits/planning-directions/kit.json`, add a picture `content/.icons/planning-<id>.avif` (256x256 AVIF, at most 30 KiB) and its entry in `art/skill-icons.json`.
3. Add the lock entry with `python3 scripts/built_in_skills.py hash planning-<id>`, then run `verify` and the tests.
4. Restart the server. The kit's member list is read once per process, so a new or removed direction takes effect after a restart; edits to an existing direction's files take effect on the next proposal.

Saved defaults and Hero selections of existing users do not gain a new direction, whatever its `seed` is; that matches how the other directions behave.

### Creating your own Skill Kit

Agents are guided by `references/skills-and-kits.md` of the built-in `hagi` skill (source: `repos/cli/skills/hagi/references/skills-and-kits.md`; `hagi` is in the Core Skill Kit and so loads for every Hero). It covers writing a skill, registering a skill base, custom and scan kits, binding kits and pictures; this section is the maintainer reference it follows.

There are three ways to get a Skill Kit of your own. Which one fits depends on whether the kit ships with the server release or belongs to one user.

| Way | Where it lives | Use it when |
| --- | --- | --- |
| Built-in kit (this repository) | `content/.kits/<kit-id>/` | The kit should ship with every server release. Go through a release. |
| Custom kit | The personal data vault, `skill-kits/<id>/` (the server owns this folder) | One user wants a named set of base skills. Create it with `hagi skills kit create --name "<name>"`, then fill it with `hagi skills kit base-skills set\|add\|remove`. A custom kit has no picture. |
| Scan kit | The personal data vault, `skill-kits/scan-<baseId>/` (kit files only; the scanned folder stays where it is) | A skill base (a folder of skills the user added) should show a description, a picture and a README. |

To add a built-in kit:

1. Pick an `id`: lowercase kebab-case, at most 64 characters, not `default`, and not used by another kit.
2. Create `content/.kits/<id>/kit.json` (`schemaVersion` 1, `id`, `name`, ordered `skills`; optional `icon`, `tags`, `match`). Every slug in `skills` must already have a folder under `content/`. Do not copy skill files into the kit folder.
3. Add the picture (below), add the `icon` line to `kit.json`, and add the kit's `subject` and `accent` to `art/kit-icons.json` so it can be redrawn.
4. Add a row to `KITS.md`.
5. Run `python3 scripts/built_in_skills.py verify` and `python3 -m unittest discover -s tests -v`. No script, build or server change is needed.

### Where pictures are stored

| Picture | File | Spec | Who reads it |
| --- | --- | --- | --- |
| Built-in kit | `content/.kits/<kit-id>/icon.avif`, declared by `"icon": "icon.avif"` in `kit.json` | 256x256 AVIF, at most 30 KiB; checked by `verify` | The server, from the release package (`Resources/BuiltInSkills/.kits/`) |
| Core Skill Kit (`default`) | `repos/hagicode-core/src/PCode.Application/Resources/core-kit-icon.avif`, an embedded resource (not in `content/`) | Same as a kit icon | The server, from its own assembly |
| Built-in skill | `content/.icons/<slug>.avif`, outside the skill folder so the content hash and upstream copies stay untouched | 256x256 AVIF, at most 30 KiB; checked by `verify` | The server, from `Resources/BuiltInSkills/.icons/` |
| Scan kit | `icon.avif` in the kit's folder in the personal data vault, saved as a kit file next to `kit.json` and `README.md` | A valid AVIF, at most 30 KiB; the server checks the format and size, not the 256x256 size, so draw it at 256x256 anyway | The server, from the vault |
| User skill | `icon.avif`, `icon.webp`, `icon.png`, `icon.svg` or `icon.jpg` in the user's skill folder | At most 128 KiB, and the bytes must match the extension | The server, from the skill folder |

Rules that hold for every row:

- The server passes the file to the web client unchanged as a `data:` URI. It never draws, converts or resizes a picture, and the client draws no icon of its own.
- A picture that cannot be used is logged and dropped. A kit or skill is never hidden because of its picture; without one the client shows the first letters of the name.
- A symbolic link is never followed.
- Built-in pictures are drawn from `art/kit-icons.json` and `art/skill-icons.json` (the render steps are in "Kit icons" and "Skill icons"). `art/` is never packaged.
- Only the files in the table are read. Do not put pictures inside a built-in skill folder, because any byte change there is drift.

## Upstream tracking and updates

A skill whose lock `source.type` is `github` is a copy of `<repository>/<path>` at `ref`, plus local changes. Three commands (standard library and `git` only; they fetch from `https://github.com/<repository>.git`) keep those copies current:

```bash
python3 scripts/built_in_skills.py check-upstream [<slug> ...] [--strict] [--json]
python3 scripts/built_in_skills.py update <slug> [--ref <rev>] [--dry-run] [--no-patches] [--force]
python3 scripts/built_in_skills.py capture-patches <slug> ... | --all
```

- `check-upstream` writes nothing. For each GitHub-sourced skill it compares the upstream path at the locked `ref` with the upstream default branch. `behind` means that path changed; a new upstream commit elsewhere in the repository reports `up-to-date` with a note. `upstream-path-missing` means the path is gone from upstream HEAD, `error` means the fetch failed. `hagi` is skipped (`sync-hagi` owns it) unless named. Exit code: `0`, `2` when any fetch failed, and `1` with `--strict` when any skill is behind or missing.
- `update <slug>` fetches upstream at `--ref` (default: upstream HEAD), replays `patches/<slug>/` on it, and replaces `content/<slug>/`, the lock `ref` and `contentHash`. `version` follows `metadata.version` (or `version:`) in the new `SKILL.md`; a skill versioned by its short commit gets the new short commit; otherwise it stays and the command says so. Always run `--dry-run` first: it lists each changed file (`A`, `M`, `D`) and the new hash, and writes nothing. Nothing is written when a patch no longer applies, the new `SKILL.md` breaks the front matter rule, or the new copy would fail the release package audit of the Build Tools (`../hagibuild`; no checkout means no write); `--force` writes anyway past the front matter rule only, never past the audit. `sync-hagi` applies the same audit gate to the copy of `skills/hagi` before writing. `--no-patches` copies upstream as is, for reworking a patch by hand. `verify` runs after a real update. Nothing is committed. `update` rejects `local` skills and `hagi`.
- A skill that is `behind` can still replay cleanly: read the `A`/`D` lines of the dry run, because new upstream files that are not in `exclude.txt` become part of the skill, and a file upstream moved needs an `exclude.txt` or overlay change.
- If a license changed upstream, update the skill's license file and its row in `THIRD-PARTY-NOTICES.md` by hand.

### Local patches (`patches/<slug>/`)

Local changes to an upstream copy are recorded **outside** `content/`, in `patches/<slug>/`, so they are never published and never change a hash by themselves. The layout is the whole format, replayed in this order on a fresh upstream copy:

| Entry | Meaning |
| --- | --- |
| `exclude.txt` | One path per line (a file, or a folder with a trailing `/`), relative to the skill folder, `#` starts a comment. Upstream files that are left out. |
| `local.patch` | One unified diff (`git diff --no-index --no-prefix`, applied with `git apply -p1 -C1`). Edits to upstream text files. |
| `files/` | A tree copied over the result. Files added here (licenses, notices, `LOCAL-PATCHES.md`) and whole-file replacements. |

A skill with no local change has no `patches/<slug>/`. `capture-patches` derives the layout from the current folder against upstream at the locked `ref`, then replays it and requires the locked `contentHash`; if a diff cannot replay byte-for-byte (for example CRLF) it stores that file under `files/` instead, and it fails when nothing reproduces the folder. Rules:

- After any hand edit of an upstream copy, run `capture-patches <slug>` and `verify`, so the next update replays the edit.
- When `update` reports a patch that no longer applies: `update <slug> --no-patches`, redo the edits in `content/<slug>/` against the new upstream, run `capture-patches <slug>`, then `hash <slug>` into the lock and `verify`.
- An in-folder `LOCAL-PATCHES.md` (as in `impeccable`) is documentation that ships with the skill. It is one more added file, so it lives under `patches/<slug>/files/`. The patch layout is the source of truth for replay; the prose list in "Trimmed upstream copies" is for people.
- `patches/` holds no secrets and is committed with the repository.

## Trimmed upstream copies

Some skills are copies of an upstream folder with the upstream authoring files left out. Everything that is kept is byte-for-byte as upstream at the lock entry's `ref`, except the local edits listed below (for example `systematic-debugging` and `terraform-skill`).

- `systematic-debugging` (`obra/superpowers`, `skills/systematic-debugging`, MIT): left out `CREATION-LOG.md` and `test-academic.md`, `test-pressure-1.md`, `test-pressure-2.md`, `test-pressure-3.md`. Local edit to `SKILL.md`, because the upstream text points at skills of the `superpowers` plugin: the line that says to use `superpowers:test-driven-development` is removed (that skill is not built in), and `superpowers:verification-before-completion` is written as `verification-before-completion` (built in, so it loads whatever prefix the agent CLI adds). Reapply both when recopying from upstream.
- `live2d-from-image` (`shino369/live2d-from-image`, repository root, MIT): left out `.github/`, the dot files, the README files at the root, `assets/` (showcase video and example pictures, 17 MB), `scripts/__tests__/` and `vitest.config.js`, by `patches/live2d-from-image/exclude.txt`; `examples/vertex-ai/README.md` is kept. `SKILL.md` still links the left-out example pictures and its "Tests" section needs a standalone clone; the text stands without them. One local edit, kept in `patches/live2d-from-image/local.patch`: `build_p2l_mcp_cmd` in `scripts/live2d_pipeline.py` also starts the headless PSD2Live release (`app/psd2live-headless.jar`), which has no `MainKt` class. Tried with PSD2Live 4.1.4 headless on Linux. It needs PSD2Live, See-through (CUDA GPU) and `uv`. It sends artwork to Gemini only when the user opts in, and a web export with camera tracking turned on downloads MediaPipe files from jsDelivr and Google Storage, checked by hash.
- `ovm-live2d` (`Somiona/OpenVibeModel`, `skills/ovm-live2d`, MIT): the upstream repository `LICENSE` is added. No local edits. It names the companion skills `ovm-imgen` and `ovm-board` as optional; they are not built in.
- `build-live2d` (`stvlynn/build-live2d`, repository root, MIT): left out `README.md`, `.gitignore`, `agents/`, `docs/` (documentation pictures, 6 MB) and `examples/`, by `patches/build-live2d/exclude.txt`. No local edits.
- `humanizer` (`blader/humanizer`, repository root, MIT): kept only `SKILL.md` and `LICENSE`; everything else upstream ships (`README.md`, `CHANGELOG.md`, `AGENTS.md`, `package.json`, `.claude-plugin/`, `.cursor-plugin/`, `.codex-plugin/`, `.agents/`, `.github/`, `.gitattributes`, `agents/`, `assets/`, `scripts/`, `skills/` (a duplicate of the root `SKILL.md`) and `tests/`) is left out by `patches/humanizer/exclude.txt`. Local edits, kept in `patches/humanizer/`: `SKILL.md` gets an extended description, a "When to run it" section that makes the AI-tone pass mandatory for every English or Chinese document (not for direct output) and a "Chinese text" section, and `references/ai-tone.md` and `scripts/ai_tone_scan.py` are added as byte-for-byte copies of the files in `chinese-writing-style` (a test keeps them equal), because `humanizer` is in the Core Skill Kit and `chinese-writing-style` loads only with the `writer` kit. Edit those two files in `chinese-writing-style`, copy them to `content/humanizer/`, then run `capture-patches humanizer`. The lock entry pins it to `772ddef`, which carries version 5.0.2.
- `vercel-react-best-practices` (`vercel-labs/agent-skills`, `skills/react-best-practices`, MIT per the `license` field in its `SKILL.md`): left out `README.md`. The folder is named after the `name` in its `SKILL.md`, not after the upstream folder, so Claude Code lists it as `hagi:vercel-react-best-practices`.
- `cinetic-studio` (`Leonxlnx/cinetic`, `skills/cinetic-studio`, MIT): local edit, kept in `patches/cinetic-studio/`: `st.render` in `scripts/stage.py` defaults to `encoder="auto"`, preferring AV1 hardware encoders (`av1_nvenc`, `av1_qsv`, `av1_amf`, `av1_vaapi`), then H.264 hardware (`h264_nvenc`, `h264_videotoolbox`, `h264_qsv`, `h264_amf`, `h264_vaapi`), then `libsvtav1` and `libx264`; `recommend_concurrency()` / `--recommend-concurrency` reports concurrency and thread advice for the current machine; `scripts/listen.py` and `scripts/review.py` accept AV1 alongside H.264; `references/tools.md` documents it.
- `epic-infographics` (`OrRon/EpicInfographics`, `skills/epic-infographics`, MIT): the upstream repository `LICENSE` is added to the folder. Local edit, kept in `patches/epic-infographics/`: `scripts/animate.mjs` defaults to `--encoder auto` with the same AV1/GPU-first fallback and adds `--recommend-concurrency`, and `SKILL.md` mentions both.
- `emil-design-eng` (`emilkowalski/skills`, `skills/emil-design-eng`, MIT): the upstream repository `LICENSE` is added to the folder. No other change.
- `frontend-design`, `theme-factory`, `webapp-testing` (`anthropics/skills`, Apache-2.0): byte-for-byte as upstream, including each folder's own `LICENSE.txt`.
- `vercel-composition-patterns`, `vercel-react-view-transitions`, `vercel-react-native-skills` (`vercel-labs/agent-skills`, `skills/composition-patterns`, `skills/react-view-transitions`, `skills/react-native-skills`, MIT per the `license` field in each `SKILL.md`): left out `README.md`, and `LICENSE-NOTICE.md` is added. The folders are named after the `name` in `SKILL.md`. For `vercel-composition-patterns` and `vercel-react-native-skills` one local edit: the `description` in the front matter is folded onto one line, because the verifier rejects a block `description:` with an empty first line. Reapply it when recopying from upstream.
- `web-design-guidelines` (`vercel-labs/agent-skills`, MIT per the upstream `README.md`): byte-for-byte as upstream plus `LICENSE-NOTICE.md`. Its `SKILL.md` tells the agent to fetch the current guideline text from `vercel-labs/web-interface-guidelines` when it runs.
- `react-native-best-practices` (`callstackincubator/agent-skills`, `skills/react-native-best-practices`, MIT): left out `agents/` (a Codex agent manifest), `POWER.md` (a Kiro power entry that repeats `SKILL.md`) and `references/images/` (12 documentation screenshots, 6.4 MB), by `patches/react-native-best-practices/exclude.txt`; the upstream repository `LICENSE` is added. Nine reference files still link the left-out screenshots; the text stands without them. No local edits.
- `upgrading-react-native` (`callstackincubator/agent-skills`, `skills/upgrading-react-native`, MIT): left out `agents/`; the upstream repository `LICENSE` is added. No local edits. Its steps fetch template diffs from the network when it runs.
- `powershell-safe-invocation` (`Misaka-Mikoto-Tech/agent-skills`, `skills/powershell-safe-invocation`, MIT): the upstream repository `LICENSE` is added. One local edit, kept in `patches/powershell-safe-invocation/local.patch`: the C# example in `reference.md` reads stdout and stderr concurrently (`ReadToEndAsync()`) instead of one after the other, so a full stderr buffer cannot block the child process. `update` replays it.
- `swiftui-expert-skill` (`AvdLee/SwiftUI-Agent-Skill`, `skills/swiftui-expert-skill`, MIT): left out `agents/` (a Codex agent manifest) and `assets/` (three logo images, 420 KB; `SKILL.md` does not use them), by `patches/swiftui-expert-skill/exclude.txt`; the upstream repository `LICENSE` is added. No local edits.
- `solidity-auditor` (`pashov/skills`, `solidity-auditor`, MIT): left out `README.md`; the upstream repository `LICENSE` is added. No local edits.
- The other language skills taken from upstream on 2026-12-22 (listed in `KITS.md`, "Language skills: upstream first") are byte-for-byte as upstream plus the repository's root `LICENSE` (and `NOTICE` for `shader-programming`), kept in `patches/<slug>/files/`. No local edits.
- `terraform-skill` (`antonbabenko/terraform-skill`, `skills/terraform-skill`, Apache-2.0): the upstream repository `LICENSE` is added. One local edit, kept in `patches/terraform-skill/local.patch`: in `references/security-compliance.md` the Linux Trivy install line that pipes a remote script into `sh` is replaced by a pointer to Trivy's installation page, so the skill never tells an agent to run a downloaded script. Reapply it when recopying from upstream (`update` replays it).

## The `hagi` skill

`hagi` is the agent skill for the `hagi` CLI. It is copied from the `HagiCode-org/cli` repository, path `skills/hagi/`, which is the only place it is edited. `content/hagi/` is a byte-for-byte copy of that folder at the commit named in its lock entry. Claude Code lists it as `hagi:hagi`.

Do not edit `content/hagi/` here. To change it: edit `repos/cli/skills/hagi/` and commit in the CLI repository. The CLI repository's git hooks (`.githooks/`: `post-commit`, `post-merge`, `post-rewrite`; enabled with `pnpm run hooks:install`) then runs `python3 scripts/built_in_skills.py sync-hagi --cli ../cli`, which recopies the folder from the committed tree, sets the lock entry's `ref` to that commit and `contentHash` to the hash of the copy, and runs `verify`. The result stays uncommitted in this repository for you to review and commit. Run the same command by hand when the hooks are not installed; `--ref <commit>` picks another CLI commit. The `ref` must be pushed to `HagiCode-org/cli` before a release is built from this lock.

## Lock file

`content/built-in-skills.lock.json` has `schemaVersion: 1` and a `skills` list. Each entry records:

- `slug`: equal to the skill folder name
- `version`: the upstream or HagiCode version of the skill
- `source`: `{"type": "github", "repository", "ref", "path"}` for a skill taken from a Git repository, or `{"type": "local", "path"}`
- `contentHash`: the content hash of the folder, computed as described below

The lock file JSON schema is [built-in-skills-lock.schema.json](../hagibuild/schemas/built-in-skills-lock.schema.json). It lives in the Build Tools repository because `schemas/` is copied into every release package.

## Content hash

The hash of a skill folder is `sha256:<hex>`, computed as follows:

1. List every regular file under the skill folder, with its path relative to that folder in POSIX form (`/` separators), sorted by that path.
2. Take the SHA-256 of each file's bytes as stored. No line-ending normalisation.
3. Write, for each file in that order, the text `<relative path> TAB <file sha256 hex> LF` as UTF-8.
4. The content hash is the SHA-256 of that text.

The lock file and `.gitattributes` at the bundle root belong to no skill and are not hashed. Dot-prefixed bundle-level entries such as `.claude-plugin/plugin.json` are not skills and are checked by their own rules.

Python bytecode caches (`__pycache__/`, `*.pyc`), which appear when a skill script runs in this checkout, are not part of a skill: they are not hashed, captured as patches or shipped. The list is `IGNORED_PATTERNS`, kept equal in `scripts/built_in_skills.py` and `../hagibuild/pybuild/built_in_skills.py`.

Any byte change to a skill file changes its hash, including line endings. A CRLF conversion counts as drift.

## Updating a skill

1. Change the files in `content/<slug>/`.
2. Run `python3 scripts/built_in_skills.py hash <slug>` and copy the printed `sha256:` value into that skill's `contentHash`. Do not compute it by hand.
3. Update `version` and `source` in the same entry when the skill's origin changes.
4. Run `python3 scripts/built_in_skills.py verify`. It exits non-zero and names each offending slug and kind when anything drifts. It also runs the release package audit of the Build Tools (`../hagibuild`, needs PyYAML) on the files that would ship, so a credential or secret file is refused here with the same rule id the release build would report (`python3 scripts/built_in_skills.py audit` runs only that part). It also checks the front matter of every `SKILL.md`: the file must start with a `---` line, close it with a later `---` line, and give top-level `name:` and `description:` keys a non-empty value (inline, quoted, or a `>` or `|` block with at least one indented line). A bad front matter stops the release build too, which names the slug before any package is produced.
5. Run `python3 -m unittest discover -s tests -v`.

Verify reports these kinds of problem:

| Kind | Meaning |
| --- | --- |
| `missing-lock-entry` | A skill folder has no lock entry |
| `orphan-lock-entry` | A lock entry has no folder |
| `hash-drift` | The folder hash differs from the recorded `contentHash` |
| `missing-skill-md` | A skill folder has no `SKILL.md` |
| `invalid-front-matter` | A `SKILL.md` lacks a front matter block, has it unclosed, or lacks or leaves empty its `name` or `description` |
| `lock-invalid` | The lock file is missing, not JSON, has the wrong schema, or an entry is malformed or duplicated |
| `bundle-entry-invalid` | `.claude-plugin/plugin.json` is missing or does not name the `hagi` plugin with `"skills": "./"` |
| `kit-entry-invalid` | `.kits/` holds a file, or a kit folder holds an entry other than `kit.json` |
| `kit-file-missing` | A kit folder has no `kit.json` |
| `kit-file-invalid` | A `kit.json` is not valid JSON, has an unsupported `schemaVersion`, or its `skills` is not a list of slugs |
| `kit-folder-name-mismatch` | A kit folder's name differs from the kit `id` |
| `kit-id-invalid` | A kit id is not lowercase kebab-case or is longer than 64 characters |
| `kit-id-reserved` | A kit uses the reserved id `default` |
| `kit-id-duplicate` | Two kit folders declare the same id |
| `kit-name-empty` | A kit name is empty |
| `kit-member-duplicate` | A kit lists the same slug twice |
| `kit-member-missing-skill` | A kit lists a slug that has no skill folder under `content/` |
| `kit-icon-missing` | A kit declares `icon.avif` in `kit.json` but its folder has no such file |
| `kit-icon-invalid` | A kit icon is not named `icon.avif`, is not an AVIF, is not 256x256, or is over 30 KiB |
| `skill-icon-invalid` | A file in `content/.icons/` is not named `<slug>.avif`, is not an AVIF, is not 256x256, or is over 30 KiB |
| `skill-icon-orphan` | A skill picture in `content/.icons/` has no skill folder under `content/` |

Kit findings name the kit folder (for example `.kits/designer`), and the message names the kit id and the slug.

## The `visualise` skill

`visualise` is installed from HagiCode's own repository, `HagiCode-org/skills-visualise`, not from the upstream `bentossell/visualise`. Its folder holds that repository's `SKILL.md` and `references/` only. Its `README.md` and git metadata are not copied.

Status: the lock entry for `visualise` names `HagiCode-org/skills-visualise` at commit `6ffdc61` (full hash `6ffdc613582f0c2829594c3e56132db14bc92071`), which is on that repository's `main` branch.

To update `visualise`:

1. Commit the change in `HagiCode-org/skills-visualise`. The lock `ref` must name a commit that contains the files being copied.
2. Copy `SKILL.md` and `references/` from that commit into `content/visualise/`. Read them with `git show` or a clean checkout, not the working tree. Leave out `README.md` and `.git`.
3. Set the `visualise` lock entry to `source` `{"type": "github", "repository": "HagiCode-org/skills-visualise", "path": ".", "ref": "<full commit>"}`, `version` to the short commit hash, and `contentHash` to the output of `hash visualise`.
4. Run `verify`.

## Consumers

- **Release build** (`repos/hagibuild`): `pybuild/built_in_skills.py` verifies this folder and stages it into each package as `lib/Resources/BuiltInSkills/`. It reads the folder from `project.builtInSkillsDirectory` in its `configuration.yaml`, which defaults to `../built-in-skills/content`. A build needs this repository checked out beside `repos/hagibuild`.
- **Server, local development** (`repos/hagicode-core`): `BuiltInSkills:SourceRoot` in `src/PCode.Web/appsettings.Development.yml` reads this folder directly in `Source` mode. Production and the packaged server read the copy in the release package, not this folder.

## License

The files HagiCode wrote in this repository (the script, the tests, the lock file, the plugin manifest and the documentation) are under the MIT License in `LICENSE`.

The skill folders under `content/` that were copied from other projects keep the license of their source. `THIRD-PARTY-NOTICES.md` lists each source, its license and its copyright holder. The upstream license file, and for `impeccable` its `NOTICE.md`, sits inside the skill folder, because only skill folders are copied into a release package. The lock hash covers those files.

Added files that are not in the upstream folder include: `LICENSE`, `LOCAL-PATCHES.md` and `reference/data-preview.md` in `impeccable`, the six `ponytail*` folders, `systematic-debugging`, `verification-before-completion` and `emil-design-eng`; `NOTICE.md` in `impeccable`; `LICENSE-NOTICE.md` in `vercel-react-best-practices`, `vercel-composition-patterns`, `vercel-react-native-skills`, `vercel-react-view-transitions` and `web-design-guidelines`. `hagi` and `visualise` are not edited here, so their license statements are only in `THIRD-PARTY-NOTICES.md`.

Not yet done: the release build copies only skill folders, the lock file and the plugin manifest, so `THIRD-PARTY-NOTICES.md` and `LICENSE` do not reach a release package.

## Working on this repository

Do not edit a `contentHash` by hand; take the value from the `hash` command. See `AGENTS.md` for the notes for coding agents.
