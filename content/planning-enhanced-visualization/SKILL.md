---
name: planning-enhanced-visualization
description: Planning direction for HagiCode proposals (enhanced-visualization). Injected by the HagiCode server during proposal generation (由 HagiCode 服务端在提案生成时注入，不要单独调用). Do not invoke this skill on its own.
---

- Enhanced visualization: when the proposal changes a user interface, draw it with the built-in `visualise` skill (listed as `hagi:visualise` on Claude Code) so the mockup shows layout, density, colour roles and states that text and Mermaid cannot. Keep Mermaid for flows, sequences, states and data models.

### `enhanced-visualization` direction
If enabled, use the built-in `visualise` skill for every visual element that Mermaid does not support. A visual mockup of each changed interface is one such element, and it goes in `proposal.md`. `design.md` may add further visuals where an element is easier to judge by eye.

**Skill requirement**:
- Load the `visualise` skill before writing the first visual. On Claude Code it is listed as `hagi:visualise`.
- If the skill is not available to this run (the user disabled it, or the CLI cannot load it), say so in your summary, keep Mermaid and prose for the affected content, and draw each affected interface prototype as a plain ASCII wireframe in a fenced code block in `proposal.md` (one interface element per wireframe, followed by a one-line caption). This ASCII fallback applies only when the skill is unavailable.
- If the run plans no UI change and no other element that Mermaid cannot express, no visual is required. Do not report that as an error.

**What stays in Mermaid**: flows, sequences, state lifecycles, entity relationships and data models. Do not redraw those with the `visualise` skill.

**Visual format**:
- Write each enhanced visual as one fenced `visualizer` block (a fragment only: no `<html>`, `<head>` or `<body>`), followed by a one-line caption that says what the visual asserts and which section it supports.
- Use the application's theme variables (`var(--foreground)`, `var(--background)`, `var(--muted-foreground)`, `var(--border)`, `var(--color-background-secondary)`, `var(--border-radius-md)`) and do not hard-code a colour, hex value or dark-mode rule. Colour is not a signal: express status and grouping with labels and shape.
- One focused visual per interface element; split a large screen into several visuals rather than one dense one.

**Forbidden while the skill is available**: ASCII wireframes, box-drawing interface sketches and any other text-art mockup in any proposal artifact. An enhanced visual replaces them.

**Stage boundary**: visuals are planned content. Write them only into the proposal artifacts. Producing them does not edit source files, run builds or tick any task.

**Example UI Mockup** (visualizer fence, theme variables only):
```visualizer
<svg width="100%" viewBox="0 0 680 240">
  <rect x="0.5" y="0.5" width="679" height="239" rx="8" style="fill: var(--background); stroke: var(--border); stroke-width: 0.5"/>
  <text x="24" y="36" style="fill: var(--foreground); font-size: 14px; font-weight: 500">Sign in</text>
  <text x="24" y="70" style="fill: var(--muted-foreground); font-size: 12px">Email address</text>
  <rect x="24" y="80" width="632" height="36" rx="4" style="fill: var(--color-background-secondary); stroke: var(--border); stroke-width: 0.5"/>
  <text x="36" y="103" style="fill: var(--muted-foreground); font-size: 14px">name@company.com</text>
  <text x="24" y="146" style="fill: var(--muted-foreground); font-size: 12px">Password</text>
  <rect x="24" y="156" width="632" height="36" rx="4" style="fill: var(--color-background-secondary); stroke: var(--border); stroke-width: 0.5"/>
  <rect x="24" y="204" width="120" height="28" rx="4" style="fill: var(--foreground)"/>
  <text x="84" y="222" text-anchor="middle" style="fill: var(--background); font-size: 12px">Sign in</text>
  <text x="160" y="222" style="fill: var(--muted-foreground); font-size: 12px">Shows an inline error when the password is empty</text>
</svg>
```
*Caption: the sign-in form has one field per credential and a single primary action. Supports the UI Changes section.*
