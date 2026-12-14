---
name: design-md-authoring
description: >
  Write a DESIGN.md or design-token document for a product UI: principles, color roles, type scale, spacing, radii, elevation, motion, component rules, light and dark themes, and do and don't lists.
  Use when the user asks for a DESIGN.md, a design system summary, a style guide, design tokens, or wants agents to build UI consistently with an existing look.
  Trigger phrases: DESIGN.md, design tokens, style guide, design system doc, color roles, type scale, 设计规范, 设计令牌, 样式指南.
---

# DESIGN.md authoring

A DESIGN.md is a short written contract between a product's design decisions and the people and agents who build its interface. It records the decisions (what the product feels like, which color means what, how large text is) so a new screen can be built without asking. It is not a brand book full of photos, and it is not a dump of a component library's source.

## When to use

- The user asks for a DESIGN.md, a style guide, a design-system summary, or design tokens for a product UI.
- Several screens or several agents drift apart in color, spacing or type and need one reference.
- A redesign needs its decisions written down before implementation starts.
- Not for a one-off visual brief for a single page; a plain brief is enough there.

## Core principles

1. Name roles, not raw values. `surface`, `on-surface`, `accent`, `danger` say what a color is for. Hex codes live in one table and everything else refers to roles.
2. Give each value a reason in one sentence. "Radius 8 px: controls feel friendly without looking playful." Agents copy intent better than bare numbers.
3. Keep the token set small and used consistently. A small scale used everywhere beats a large scale used once.
4. Describe states. Default, hover, focus, pressed, disabled, error and loading. A component rule without states is incomplete.
5. Mark what is fixed and what is a default. Brand color and logo clear space are fixed; spacing defaults may be overridden with a stated reason.
6. Write light and dark together. Each role has a light value and a dark value; the two themes are not separate designs.

## Recommended structure

Use these headings, in this order:

1. Overview: product, audience, three to five principles, one paragraph on tone.
2. Color: role table with light and dark values, the text-on-background pairs that must pass contrast, and status colors.
3. Typography: font families with fallbacks, a type scale (name, size, line height, weight, use), and rules for truncation and numerals.
4. Spacing and layout: base unit, the scale steps, container widths and breakpoints in plain terms.
5. Shape: radius scale, border widths, and when a border is used instead of a fill.
6. Elevation: levels and what each means (resting, floating, modal), not only shadow values.
7. Motion: durations by purpose (feedback, transition, entrance), easing names, and the reduced-motion behavior.
8. Components: for each core component, its anatomy, variants, states and one or two rules.
9. Iconography and imagery: style, grid size, stroke rules, and the alt-text policy.
10. Do and don't: five to ten pairs, each with a short reason taken from real mistakes.
11. Token appendix: every role with a machine-readable name and value (CSS custom properties or JSON), generated from the tables rather than maintained twice.

## Workflow

1. Collect inputs: existing screens, brand assets, the product's real states, and the platforms it ships on.
2. Draft principles and the color role table first. Color decisions drive contrast and dark mode.
3. Fill the type scale and spacing from the existing UI. Measure what is in use before inventing steps.
4. Write component rules only for components that appear at least twice.
5. Check every text-on-background pair against WCAG 2.2 AA contrast: 4.5:1 for body text and 3:1 for large text and essential non-text UI parts.
6. Write the do and don't list from mistakes actually seen in the product.
7. Derive the token appendix from the tables and check that the names match exactly.
8. Ask someone who builds the UI to create a new screen from the document alone. Record every question they had and answer it in the document.

## How agents should consume it

- Read the whole document before writing UI code. Reference role names in code, never hex values copied from the table.
- When the document has no value for a case, do not invent one silently. Use the closest role and report the gap.
- Treat "must" rules as hard constraints and "should" rules as defaults that a screen may override with a reason.
- Never change a token in code to suit one screen. Propose a change to the document instead.

## Checklist

- Every color role has a light value, a dark value and a contrast check.
- The type scale has a short list of steps, and each step names its use.
- Radii, spacing and durations come from scales, not free values.
- Focus style is defined for every interactive component.
- Reduced-motion behavior is stated.
- No value appears without a role or a reason.
- The token appendix matches the tables exactly.

## Common pitfalls

- A brand palette pasted in without roles, so dark mode becomes guesswork.
- Elevation described only as CSS shadow values, so each platform invents its own meaning.
- Components documented by screenshots with no states or behavior.
- A do and don't list that says "use good spacing".
- A design file and this document disagreeing, with no owner to settle it.

## Output format

Return one Markdown file with the headings above, followed by a short list of open questions for the user. Keep each section to what a builder needs; a section longer than a screen usually needs splitting or cutting.
