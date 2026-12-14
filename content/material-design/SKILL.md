---
name: material-design
description: >
  Apply Material Design, mainly Material 3, to an Android, Compose, web or cross-platform interface: color roles, type scale, shape, elevation and surfaces, state layers, motion, components and adaptive layout.
  Use when the user builds or reviews a screen that should follow Material guidance, asks how to map a brand onto Material color roles, or asks which Material component fits a task.
  Trigger phrases: Material Design, Material 3, M3, Material You, dynamic color, state layer, Material component, Compose Material, 材料设计.
---

# Material Design

Material Design is Google's design system. Material 3 (M3) is its current generation. This skill gives the working rules for applying it. It summarizes principles in plain words; for exact token names, values, sizes and component anatomy, check the current official guidance at m3.material.io and the documentation of the Material library you use (for example Jetpack Compose Material 3 or Material Web). Do not rely on values from memory.

## When to use

- Building or reviewing an Android, Compose, Flutter or web screen that should look and behave like Material.
- Mapping a brand color onto Material color roles, or choosing a light and dark scheme.
- Choosing between Material components (navigation bar, rail, drawer, top app bar, FAB, chips, sheets, dialogs).
- Not for Apple or Windows apps; use the matching skill for those platforms.

## Core principles

1. Material as a metaphor: surfaces have physical-feeling layers, and motion explains what changed.
2. Bold, graphic, intentional: type, color and shape carry hierarchy, not decoration alone.
3. Motion that provides meaning: it shows where something came from and where it goes.
4. Adaptive by default: one design works from phone to large window through layout classes, not separate apps.
5. Color is a system of roles: the UI reads through roles such as primary, surface and error, and a seed color can generate a whole scheme.

## Color roles

- Use role pairs: a container color and its matching "on" color (for example a primary container and the color for content on it). Never place text on a background without its paired role.
- Surfaces come in tonal levels (lowest to highest container). Use the level to show hierarchy instead of heavy shadows.
- Dynamic color derives the scheme from the user's wallpaper or a seed color. Keep brand-critical elements in fixed roles if the product needs a constant identity.
- Check contrast for every pair in both light and dark themes. Use WCAG AA (4.5:1 body text) as the floor.

## Type, shape, elevation

- Type uses a scale of named roles (display, headline, title, body, label), each with small, medium and large sizes. Pick the role by purpose, not by the size you want.
- Shape uses a corner-radius scale from extra-small to extra-large, plus a full (pill) option. Components have defaults from the scale; change them only through the theme.
- Elevation is shown mainly by tonal surface color, with shadow as a supporting cue. A higher surface is lighter in the light theme and tinted in the dark one.

## State layers and motion

- Interactive states (hover, focus, pressed, dragged) appear as a translucent overlay of the content color on the component. Do not invent a separate color per state.
- Focus must be visible for keyboard and switch users in addition to the state layer.
- Motion uses the motion scheme's easing and duration tokens. Use short durations for small feedback and longer, emphasized motion for large containers. Respect the platform's reduced-motion setting.

## Components

- Buttons: a single high-emphasis filled button per view; use tonal, outlined and text buttons for lower emphasis.
- Navigation: a bottom navigation bar for three to five top-level destinations on compact widths; a navigation rail on medium and a drawer or rail on expanded widths.
- Top app bar: holds the screen title and up to a few actions; do not place primary navigation in it.
- Floating action button: at most one per screen, for the main action of that screen.
- Dialogs and sheets: use a dialog for a decision that blocks the flow; use a bottom sheet for supplementary content or choices that can be dismissed.
- Chips: for filters, input and suggestions; not for navigation.

## Adaptive layout

- Use window size classes (compact, medium, expanded) to choose the layout, not the device type.
- List-detail and supporting-pane patterns handle wide windows; avoid stretching a phone layout across a tablet.
- Keep touch targets at least the minimum size in the current guidance (48 dp is the Material reference) with spacing between targets.

## Workflow

1. Identify the destinations, the primary action of each screen, and the platforms.
2. Pick the color seed or brand roles, then generate light and dark schemes and check every pair.
3. Map each text element to a type role; map each container to a shape and surface level.
4. Choose components by the task (see the list above); avoid custom controls when a component fits.
5. Define states, focus, and motion for each interactive element.
6. Test at compact, medium and expanded widths, with large font scale, in both themes.
7. Review against the checklist below and note any deliberate deviation with its reason.

## Checklist

- Each text and icon uses a role pair, and the contrast passes in both themes.
- One primary action per screen; at most one FAB.
- Navigation matches the window size class.
- Touch targets meet the minimum size; spacing separates adjacent targets.
- Every interactive element shows a visible focus indicator and a state layer.
- Motion is brief, purposeful and reduced when the system asks.
- Text scales with the system font setting without clipping.

## Common pitfalls

- Using a filled button for every action, which removes emphasis.
- Putting primary navigation in the top app bar.
- Hard-coding hex colors instead of roles, which breaks dark mode and dynamic color.
- Treating M3 as a skin: copying the look but not the layout, states and motion behavior.
- Using a dialog for content that could be a sheet or a separate screen.

## Output format

When reviewing, list findings as: screen, element, guideline, observed problem, suggested change, and whether it blocks release. When building, state the components chosen, the roles used, and any deliberate departure from Material with its reason.
