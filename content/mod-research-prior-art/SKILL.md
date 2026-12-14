---
name: mod-research-prior-art
description: >
  Research what already exists before building a mod for a game: search modding wikis, Nexus Mods, Thunderstore,
  mod.io and the Steam Workshop, read the game's own mod support and terms, record findings and decisions in a
  MODLOG.md, and scope the mod. Use before starting any new game mod, when asked "does a mod for this already exist",
  "is this allowed", "what do the modders use", or when choosing between a new mod and an extension of an existing one.
---

# Mod research and prior art

Research is the cheapest part of a mod project. Half an hour of searching can show that the feature already exists,
that the game exposes a hook that makes the mod trivial, or that the publishing platform forbids the idea. Do this
before writing code, and keep the results in one place so the decision can be revisited later.

## When to use

- Before the first line of code for a new mod, port or extension of a game.
- When a user asks whether a mod exists, whether a feature is possible, or whether a mod may be published.
- When a mod request arrives with a vague goal ("make X better") that needs scoping.
- When a game update may have made an older mod obsolete.

## Core principles

- **Look before you build.** An existing mod that already does 80% of the job is a dependency or a reference,
  not a reason to start from zero. Also check abandoned mods: they show which hooks have already been tried.
- **Prefer the game's own extension points.** Official mod support, a plugin API, a data-file format or a loader
  beats binary patching. Record which one you chose and why.
- **Facts come from sources, not memory.** Game versions, APIs, loader versions and platform rules change. Cite the
  page, the commit or the version you read, with its date.
- **Write it down.** Findings live in `MODLOG.md` in the mod's repository (or the project notes), not only in chat.
- **Check the rules before the work.** A mod that cannot legally be redistributed on the chosen platform wastes the
  whole project.

## Workflow

1. **Define the goal in one sentence.** Name the player problem, the game version and the platform (Steam, a
   standalone mod site, or both). Write what is explicitly out of scope.
2. **Search each source and note the hits.** Check at least:
   - the game's official modding documentation, forums and Discord or announcements;
   - the community wiki or modding wiki for the game;
   - Nexus Mods, Thunderstore, mod.io and the Steam Workshop (search by game, by keyword and by the tags they use);
   - the source hosts used by modders (GitHub, GitLab) for "<game> mod" or "<game> plugin";
   - loader documentation (BepInEx, MelonLoader, or the game's own loader) and its issue tracker for the game.
3. **Classify each candidate.** For every relevant existing mod record: name, author, last update, supported game
   version, the method it uses (data files, a loader plugin, Harmony patches, a save editor), its license, and whether
   it works on the version you target. Note abandoned or broken ones as well.
4. **Read the game's mod support.** Find the official mod folder layout, any capability or trust scanner, whether
   the game is single or multi-player, and what the game's own file formats are. Note whether the game refuses mods
   that use certain APIs (file, network, process, dynamic code). Check the game build you will target.
5. **Read the terms.** Read the game's EULA or ToS on modding, the platform rules (Steam Workshop rules, Nexus and
   Thunderstore policies on redistribution and third-party assets) and the license of every library you plan to use.
   Do not redistribute game assets or another author's code without permission. When a rule is unclear, record the
   question and ask the user rather than guessing.
6. **Decide: build, extend, or do not build.** Options are: a new mod; a configuration or data-file change that needs
   no code; a contribution to an existing mod; a patch for someone else's mod. Give the reason in one or two lines.
7. **Scope the mod.** Write a short list of features, a list of explicit non-goals, and the first version that
   could be useful on its own. Keep the first release small; later versions come after the first one is tested.
8. **Update the log.** Append the decision and the sources to `MODLOG.md` (format below) before writing code.

## MODLOG.md format

```markdown
# MODLOG

## 2026-12-13 Research: <short title>
- Goal: <one sentence>
- Sources read: <url or name, version or date>
- Existing mods: <name by author, status, method, license>
- Game extension points: <official API, data files, or none>
- Terms: <rule found, where, and what it means for us>
- Decision: <build / extend / no>, because <reason>
- Open questions: <items to ask the user or verify in game>
```

Add one entry per decision. Never delete an entry; add a new one when a decision changes.

## Pitfalls

- Trusting a search engine snippet for a game version. Open the page and check the date and the version it names.
- Copying code from an existing mod without checking its license. Reading it to learn the approach is fine; copying
  it needs the license to allow that, and an attribution line in the notice.
- Assuming a mod that worked on last year's game build still works. Record the build it was verified on.
- Choosing a platform before checking that its rules allow the mod. Some games and platforms refuse mods that
  bundle game files or that read process memory.
- Scope creep during research: note good ideas in an "after v1" list and keep moving.
- Treating "nobody has done it" as proof of feasibility. Check that the game exposes what the feature needs.

## Checklist before writing code

- [ ] Goal, non-goals and the first release are written in `MODLOG.md`.
- [ ] Each source searched is listed, with its date or version.
- [ ] Existing mods were checked for the target game version, method and license.
- [ ] The game's mod support and extension points are recorded.
- [ ] The EULA, platform rules and library licenses were read; open questions are recorded.
- [ ] The decision (build, extend or no) has a reason.
