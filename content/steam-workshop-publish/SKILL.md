---
name: steam-workshop-publish
description: >
  Publish a new Steam Workshop item for a mod, or update an existing one: item metadata, visibility, preview image,
  per-language titles and descriptions, tags, the change note, the required item id, dependencies on other items,
  the Workshop legal agreement, and a dry run before any upload. Use when creating or updating a Steam Workshop item,
  changing its preview or description, or checking what a submission would send. Trigger phrases: Steam Workshop,
  publishedFileId, workshop item, preview image, change note, visibility, required items, legal agreement.
---

# Steam Workshop publish

A Workshop submission is public, reaches every subscriber, and an update cannot be cancelled once Steam accepts it.
Treat every upload as a release. The job is to make the plan visible, get explicit approval for that exact plan, send
once, and verify what Steam now shows.

## When to use

- Creating the first Workshop item for a mod.
- Updating the content, title, description, preview, tags or visibility of an existing item.
- Replacing only the preview image of an item.
- Reviewing what a planned upload would send before anyone approves it.

## Core principles

- **The item id is the identity.** Store the `publishedFileId` returned on creation and never replace it. Updating
  with a wrong id can overwrite another author's item or create a duplicate.
- **Dry run first, every time.** Show the account, app id, item id, visibility, files, preview, title, description
  and change note. Send only after the owner approves that exact plan.
- **Upload is a separate, explicit step.** Any tool that writes to Steam should require an explicit flag, and the
  agent must not set it on its own initiative. Do not work around a refusal.
- **Send only what changed, or use the narrow command.** A full content upload also re-sends the content folder and
  settings. Updating only a preview should use the preview-only path when the tool has one.
- **Keep the remote state as the reference.** Read the item back after each write and report what Steam shows.

## Workflow

1. **Confirm the target.** Record the app id, the item id (or "new"), the owning account and the intended visibility.
   Do not infer the app id from a folder name.
2. **Check the Steamworks prerequisites.** The Steam client must be running and logged in with an account that owns
   the app (or has publishing rights). Use the Steamworks documentation for the current SDK or wrapper requirements.
3. **Prepare the item data.** Keep one metadata file per item (title, description per language, tags, visibility,
   preview path, content folder, change note, dependencies). Keep it out of the uploaded content.
4. **Validate locally.** Check the title and description lengths against the current Steamworks limits, the preview's
   file type and size, that the content folder holds only shipped files, and that every tag exists in the game's list
   of Workshop tags. Read that list from the game's public Workshop page; do not invent tags.
5. **Write the change note** for an update: short, what changed for players, in each language the item uses.
6. **Dry run.** Run the publish tool without its write flag. Read its plan line by line, including skipped languages and
   any warning about the legal agreement.
7. **Show the plan and wait.** Present the plan in a short table. Wait for the owner to approve this exact plan. A
   change to any field means a new dry run.
8. **Send once.** Run the write with the approval flag. Keep the output.
9. **Verify.** Read the item back from Steam: title, visibility, preview, tags, dependencies and the update time. Report
   those values.
10. **Record the result.** Write the item id, the version published and the time into the project's release log.

## Metadata shape (example)

```json
{
  "publishedFileId": "0",
  "appId": 123456,
  "visibility": "public",
  "tags": [],
  "titles": { "english": "My Mod", "schinese": "我的模组" },
  "descriptions": { "english": "descriptions/en.txt", "schinese": "descriptions/zh-CN.txt" },
  "preview": "preview.png",
  "contentPath": "build/output",
  "changeNote": "English: Fixed a save-loading bug.\n中文：修复了存档读取问题。"
}
```

- `"0"` means "not created yet". After a create, write the returned id back and commit that file.
- Visibility values follow the Steamworks options (public, friends-only, private, unlisted). Choose `private` for
  a first test upload when the owner wants a hidden check first.
- Use the language codes the Steamworks docs list, and supply every language you claim to support.

## Descriptions, previews and dependencies

- Descriptions use the Steam text format (BBCode-like tags). Convert Markdown deliberately and check the rendered
  result after the upload.
- Preview images: a supported image type, at or below the current size limit, with the mod's name readable at
  thumbnail size. The preview is the first thing a subscriber sees.
- Dependencies between items are declared on the item (the Steamworks "required items" relation). Subscribers are
  prompted to install them; keep this list in sync with what the mod actually requires.

## Legal agreement and account

- Steam can hold an item hidden until the account accepts the Workshop legal agreement on the Steam website. Tell the
  owner; the agent must not try to accept it.
- The account used for the upload is the owner of the item. Never upload with a different account, and never copy an
  item to another account.

## Verification after the write

- Title, visibility, tags and preview match the plan.
- The update time advanced, so the write really happened.
- The description renders correctly on the item page.
- Dependencies, if any, are shown and resolve.

Report the values Steam returned, not only "the upload succeeded".

## Pitfalls

- Uploading a build folder that still contains game DLLs, debug hooks or local settings (see `mod-packaging-and-release`).
- Sending an update with a change note that describes the wrong build, or a note in one language only when the item
  has two.
- Retrying a failed write without reading the item first; the earlier attempt may have partly applied.
- Creating a second item because the id was not saved. This splits subscribers and reviews across two items.
- Using a preview that is larger than the limit, or an animated image the platform does not accept, and assuming the
  upload will fix it.
- Typing tags from memory. Tags are per game and change.

## Checklist

- [ ] App id, item id, owner account and visibility confirmed with the owner.
- [ ] Metadata validated: lengths, languages, preview, tags, content folder.
- [ ] Dry run output read in full; skipped languages and warnings understood.
- [ ] Owner approved the exact plan; the write ran once with the approval flag.
- [ ] Item read back; title, visibility, preview, tags and update time reported.
- [ ] `publishedFileId` kept in the metadata file and the release log.
