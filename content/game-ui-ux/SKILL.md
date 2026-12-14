---
name: game-ui-ux
description: >
  Design and review game UI and UX: HUD design, readability, feedback, menus, controller, keyboard, mouse and touch input, prompts, onboarding, accessibility options, localization and performance.
  Use when designing or reviewing a HUD, menu, settings screen, input scheme or in-game tutorial prompt, or when players report that text is unreadable, controls are confusing, or the UI is slow.
  Trigger phrases: game UI, HUD, game menu, controller navigation, input prompts, accessibility options, colorblind mode, subtitles, game localization, UI performance, 游戏界面, 游戏 UI, 手柄操作.
---

# Game UI and UX

Game UI has to be read in motion, often at a distance, and often while the player is doing something else. It must be fast, clear and fair across inputs. This skill covers the HUD, menus, input, feedback, accessibility options, localization and performance. It assumes the game's engine provides its own UI framework; the principles apply regardless of engine.

## When to use

- Designing or reviewing a HUD, inventory, map, pause menu, settings screen or shop.
- Designing the input scheme for controller, keyboard and mouse, or touch.
- Writing or placing tutorial prompts and button glyphs.
- Adding accessibility options, or checking an existing game against them.
- Diagnosing UI problems: unreadable text, unclear feedback, sluggish menus, or text that breaks in another language.

## Core principles

1. Show what matters now. Every element on the HUD must earn its place during play; the rest belongs in a menu or appears on demand.
2. Readability at the real viewing distance. Test on the target screen size, in the worst lighting the game allows, and from the usual seating distance on a TV.
3. Feedback is immediate and layered. A press produces a visual, and where appropriate an audio and haptic response, within a fraction of a second, and each channel carries the same meaning.
4. Input-agnostic by design. Every function works on the supported inputs, and prompts show the glyphs of the device the player is using.
5. Never punish the player for the interface. Menus must be quick to exit and must not hide the main action.

## HUD

- Prioritize: health and critical resources always visible; secondary information shown when it changes; detail on request.
- Keep HUD elements out of the central action area unless they are the action. Respect the platform's safe zones on TV and handheld screens.
- Use icons with text labels where the meaning is not universal, and keep icon families consistent.
- Animate changes in values briefly so the player notices them without a flashing effect that is harsh to watch.
- Use a consistent position for each type of information so players build muscle memory.

## Readability

- Text contrast meets at least WCAG AA levels against its backdrop, and the backdrop works over varied scenery (use a scrim, outline or panel).
- Minimum text size is set by the target screen and distance; test it at the smallest supported resolution.
- Do not rely on color alone for team, state or damage; add shape, icon or pattern.
- Keep fonts legible at small sizes and avoid decorative fonts for body text.

## Feedback

- Each action has a response: pressed state, hit confirmation, pickup sound, and a state change.
- Layer feedback so that the important information survives if a channel is off (for example captions for sound and a visual cue for haptics).
- Keep effects proportional. Heavy screen shake or flashing for every event makes the important ones harder to see.
- Measure the input-to-response time in the real build; the response must feel instant.

## Menus and navigation

- Design controller-first, then map keyboard and mouse. Every menu must be reachable with directional input and a single confirm and back.
- Keep the focus visible at all times and make the initial focus the most likely next action.
- Use the same back button everywhere and the same confirm button across screens.
- Keep menus shallow: a common function should be two or three steps from the main menu.
- Let the player exit at any time without losing progress from a confirmed action.
- Show the controls for the current screen in a persistent hint bar.

## Input schemes

- Support remapping for every action on each supported input.
- Use prompts that change with the active device; mixing glyphs from two devices confuses players.
- Check dead zones, sensitivity and invert options for sticks; provide a reset to default.
- For touch, place controls in thumb reach, make targets large enough for the platform, and avoid hiding controls under a finger's usual area.
- Keep the number of simultaneous inputs low for common actions; avoid chords for frequent actions.

## Onboarding prompts

- Show a prompt at the moment the action is possible, and remove it once the player has used the action.
- Keep prompts short: the verb and the input.
- Avoid pausing the game for a tip unless the moment is safe; prefer inline hints.

## Accessibility options

- Subtitles with speaker names, adjustable size, background and color.
- Colorblind modes or palette choices, and alternate shapes for color-coded information.
- Text size or UI scale options.
- Reduced motion and reduced screen shake; flash reduction; no essential information in a flash.
- Aim assist, hold-or-toggle options for repeated inputs, and difficulty options that remove time pressure where it blocks play.
- Remappable controls and a single-button mode where the design allows it.
- Audio cues with a visual equivalent.

## Localization

- Plan for text expansion: some languages are much longer than English. Leave room in buttons, labels and HUD slots, and let text wrap or scale.
- Support right-to-left layout where a supported language needs it.
- Confirm that the font covers every character set the game ships, including CJK glyphs when needed.
- Keep strings out of images, and keep glyph prompts separate from text so they can be swapped per device.
- Avoid concatenating strings in code; use placeholders the translator can reorder.

## Performance

- Batch UI draw calls and use texture atlases for icons.
- Avoid rebuilding full layouts every frame; update only changed elements.
- Avoid per-frame allocation for text and lists; pool elements in long lists.
- Measure the UI cost in the frame profiler on the lowest supported hardware.
- Keep menus responsive while the game loads, with progress feedback.

## Checklist

- HUD shows only what matters in play; safe zones respected.
- Text and essential icons are readable at the real distance and size.
- Every action has immediate feedback on each channel.
- Every function works on each supported input; prompts match the device.
- Menus are controller-first, have visible focus and a consistent back action.
- Accessibility options cover subtitles, colorblind support, motion and remapping.
- Localization is tested with the longest language and a right-to-left check where relevant.
- Menu performance is measured on the lowest supported hardware.

## Common pitfalls

- Designing menus only with a mouse, then making controller navigation an afterthought.
- Glyphs for the wrong device after the player switches input.
- Text fitted to English and then clipped in German or Russian.
- Colors as the only team or danger indicator.
- Tutorial pop-ups that pause the action at the worst moment.
- Accessibility options added at the end and not tested with players who use them.

## Output format

For a UI review, list: screen or element, problem, input or language affected, evidence (screenshot, capture or playtest note), severity, and suggested fix. For a design, state the input schemes supported and the accessibility options included.
