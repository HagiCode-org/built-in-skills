---
name: fluent-design
description: >
  Apply Microsoft's Fluent design and the Fluent 2 design system to Windows and web interfaces: principles, design tokens, typography, iconography, layout and navigation, materials such as Mica and Acrylic, accessibility, and how WinUI and Fluent UI web components map to each other.
  Use when designing or reviewing a Windows app or a web app that should follow Fluent, choosing tokens or materials, or mapping a WinUI control to a web equivalent.
  Trigger phrases: Fluent design, Fluent 2, Fluent UI, WinUI, Mica, Acrylic, Windows 11 design, design tokens, Segoe UI, 流畅设计.
---

# Fluent design

Fluent is Microsoft's design system. Fluent 2 is its current cross-platform form, with shared design tokens used by Windows (WinUI and the Windows App SDK) and by the web (Fluent UI React components). This skill summarizes the working rules. For exact token names, values, control anatomy and material behavior, check the current Fluent documentation on Microsoft's design site and in the Fluent UI and WinUI docs, and read the token files of the version you use.

## When to use

- Designing or reviewing a Windows desktop app, or a web app that should share Windows' visual language.
- Choosing or naming design tokens, or deciding how a surface, background or accent should look.
- Choosing Mica or Acrylic for a window or flyout, or checking how materials behave when transparency is turned off.
- Mapping a WinUI control onto its Fluent UI web equivalent, or the reverse.
- Not for Material or Apple platform work; use those skills instead.

## Core principles

Fluent describes five ideas. Use them as the test for any screen:

1. Light: the interface guides attention with light, contrast and focus, not with heavy borders.
2. Depth: layers show what sits above what; elevation and material explain structure.
3. Motion: animation gives feedback and continuity, and stays short and purposeful.
4. Material: surfaces can be translucent or textured to show context, with a solid fallback.
5. Scale: the same design works from a small touch device to a large display and from pointer to keyboard.

## Design tokens

- Fluent 2 separates raw values (a palette of neutral and brand ramps) from semantic tokens that describe purpose, such as a neutral background, a foreground for body text, a brand foreground, or a stroke for a control border.
- Build screens with semantic tokens only. A raw palette value in a component is a sign of a missing token, not a design choice.
- Shadows, corner radii, stroke widths and spacing come from token scales. Keep spacing on the base grid the Fluent guidance uses.
- Support light, dark and high-contrast themes by changing token values, not component code.

## Typography and iconography

- Windows uses Segoe UI Variable for interface text. On the web, use the Fluent font stack with system fallbacks, and do not assume the font is installed.
- Use the named type ramp (caption, body, subtitle, title, display) so hierarchy stays consistent. Use weight changes sparingly.
- Icons come from the Fluent System Icons set in regular and filled variants. Use filled icons for selected states and regular icons otherwise, and keep one icon family per product.
- Every icon-only button needs an accessible name and a tooltip.

## Layout and navigation

- Use a consistent spacing grid and a clear content width; long text lines should stay readable.
- Windows apps commonly use a navigation pane (left, collapsible) for top-level sections and a command bar for actions. Keep the most used commands visible and move the rest into an overflow menu.
- Use flyouts and menus for secondary choices, dialogs for decisions that need confirmation, and content dialogs only when the user must respond.
- Support resizing: adapt the layout for narrow windows before the content is cut off.

## Materials

- Mica is an opaque material that picks up the desktop wallpaper tint. It suits long-lived window backgrounds, the base layer of an app window.
- Acrylic is a translucent, blurred material. It suits transient surfaces such as flyouts and menus, and surfaces that sit over other content.
- Each material needs a solid fallback for when transparency effects are off or unsupported. Check that text contrast still passes on the fallback.
- Do not stack materials on each other without a clear reason; too many translucent layers reduce legibility.

## Accessibility

- Support keyboard navigation and visible focus everywhere; the focus order must follow the visual order.
- Test with Narrator on Windows and with a screen reader on the web. Give every control a name, role and state.
- Support high contrast themes and the system text scale. Check contrast for text and for control boundaries.
- Respect the system's reduced-motion and transparency settings.

## WinUI and web mapping

- Map by purpose, not by name. For example, a WinUI navigation view corresponds to a web side navigation in Fluent UI; a WinUI content dialog corresponds to a web dialog. Confirm each pair in the current component docs, because not every control has an exact equivalent.
- Keep token names aligned across the two platforms so a designer's semantic role has the same meaning in both.
- Where a Windows-only material such as Mica has no web equivalent, use a solid surface token and note the difference in the design doc.

## Workflow

1. Name the surfaces and the semantic tokens the screen needs before choosing any value.
2. Pick the navigation pattern and the command placement for the window size range.
3. Choose type ramp steps and icons from the families in use.
4. Decide where Mica or Acrylic is used, and define the solid fallback for each.
5. Define focus, hover, pressed and disabled states from the tokens.
6. Test at the narrowest and widest window sizes, in light, dark and high-contrast themes, with keyboard only and with Narrator.
7. Record every departure from Fluent with its reason.

## Checklist

- All colors, radii and spacing come from semantic tokens.
- Navigation and command placement hold at narrow and wide window sizes.
- Each material has a solid fallback that passes contrast.
- Icon-only controls have names and tooltips.
- Focus is visible and the order follows the layout.
- High contrast and the system text scale work without clipping.
- Platform controls are used before custom ones.

## Common pitfalls

- Using raw palette colors in components, so themes break.
- Layering Acrylic over Acrylic until text is unreadable.
- Designing only for the wide window and letting the navigation or command bar collapse badly.
- Treating a web mock as the Windows spec, or the reverse, without checking the control docs.
- Hiding commands in an overflow menu when they are used on every visit.

## Output format

When reviewing, list findings as: surface, element, Fluent guidance, observed problem, suggested change, and severity. When designing, state the token roles used, the material choices with their fallbacks, and the control mapping for each platform.
