---
name: apple-hig
description: >
  Apply Apple's Human Interface Guidelines to an iOS, iPadOS, macOS, visionOS, watchOS or tvOS interface: clarity, deference and depth, navigation, touch targets, Dynamic Type, SF Symbols, materials, system colors, dark mode and accessibility.
  Use when designing or reviewing an Apple-platform screen, choosing navigation or controls for an iPhone, iPad or Mac app, or checking that an app respects system text size, dark mode and accessibility settings.
  Trigger phrases: Apple HIG, Human Interface Guidelines, iOS design, macOS design, SF Symbols, Dynamic Type, Liquid Glass, tab bar, 苹果设计规范, iOS 界面.
---

# Apple Human Interface Guidelines

Apple's Human Interface Guidelines (HIG) describe how apps should look and behave on Apple platforms. This skill summarizes the working rules. The HIG changes with each OS release, so for exact sizes, current materials guidance and platform-specific patterns, read the current HIG at developer.apple.com/design and the platform's latest release notes. Do not rely on memory for numbers.

## When to use

- Designing or reviewing an iPhone, iPad, Mac, Apple Vision Pro, Apple Watch or Apple TV interface.
- Choosing navigation (tab bar, navigation stack, sidebar, sheet) or controls for an Apple platform.
- Checking support for Dynamic Type, dark mode, Reduce Motion, Increase Contrast and VoiceOver.
- Not for cross-platform Material or Windows work; use the matching skill there.

## Core principles

1. Clarity: text is legible, icons are precise, and functions are obvious at a glance.
2. Deference: the interface supports the content and steps back from it; chrome stays quiet.
3. Depth: layers and motion show hierarchy and the relation between screens, so users know where they are.
4. Use the system: system fonts, system colors, standard controls and SF Symbols behave correctly for free, including accessibility.
5. Consistency with the platform: a user who knows one Apple app should know how yours navigates.

## Navigation

- iPhone: a tab bar for a small set of top-level sections (keep it to a few, avoid more than the bar can show); a navigation stack for drill-down; sheets for self-contained tasks that can be dismissed.
- iPad: use a sidebar for sections and support multiple columns, and keep it usable in split view and multitasking sizes.
- Mac: use menus, toolbars, sidebars and windows; support keyboard shortcuts and standard commands.
- visionOS: windows, volumes and ornaments; keep content comfortably in the field of view and rely on look-and-tap interaction.
- Do not mix tab bars and sidebars in the same hierarchy. Do not hide the only route to a feature behind a gesture.

## Layout, touch and pointer

- Use the minimum touch target from the current HIG (44 by 44 points is the long-standing reference on iOS) and keep spacing between targets.
- Place frequent actions where thumbs reach on iPhone; keep destructive actions separated and confirmed.
- On Mac, design for pointer hover and keyboard focus as well as clicks; provide a visible focus ring.
- Respect safe areas, the Dynamic Island and the home indicator; never place controls where the system needs them.

## Typography

- Use the system font (SF) and the built-in text styles (large title, title, headline, body, callout, subheadline, footnote, caption). Pick a style by role, not by the size you want.
- Support Dynamic Type: the layout must grow and reflow at the largest accessibility sizes. Test the largest setting before shipping.
- Keep line length readable, and avoid truncating important text; allow wrapping before shrinking.

## SF Symbols, color and materials

- Prefer SF Symbols over custom icons. Match the symbol weight and scale to the adjacent text, and use the rendering modes the symbol supports.
- Use semantic system colors (labels, backgrounds, grouped backgrounds, tint) so light mode, dark mode and increased contrast work automatically. Use a custom brand color only for accents, and check its contrast in both modes.
- Materials (translucent, blurred surfaces) belong to layers that sit above content, such as bars and sheets. Check the current HIG for the material system in the OS version you target, since its guidance has been updated across releases.

## Accessibility

- Give every control a meaningful accessibility label and value; mark decorative images as hidden from assistive technology.
- Honor Reduce Motion, Reduce Transparency, Increase Contrast, Bold Text and Dynamic Type settings.
- Keep state changes announced (for example a completed upload) and keep focus order logical with VoiceOver.
- Do not convey meaning by color alone; pair color with an icon or text.

## Workflow

1. Identify the target platforms and the top-level sections, then choose the navigation pattern for each platform.
2. Use standard controls and system text styles before designing custom ones.
3. Lay out for the smallest and largest supported sizes, portrait and landscape, and with the largest Dynamic Type size.
4. Choose SF Symbols and system colors; check any custom color in light, dark and increased contrast.
5. Test with VoiceOver, Reduce Motion and the largest text size on a real device or simulator.
6. Compare with the current HIG for the platform and record any deliberate departure.

## Checklist

- Navigation follows the platform pattern and the top-level set is small.
- Touch targets meet the current minimum; spacing separates them.
- Text uses system styles and survives the largest Dynamic Type size.
- Symbols and system colors are used where they exist; custom colors pass contrast.
- Dark mode and Increase Contrast are both checked.
- Every control has a label; decorative content is hidden from assistive technology.
- Reduce Motion and Reduce Transparency are respected.

## Common pitfalls

- Building a hamburger menu on iPhone where a tab bar or a sheet fits.
- Fixed-height text containers that clip at large sizes.
- Hard-coded light colors that vanish in dark mode.
- Icons with no label, or labels that repeat the visible title awkwardly.
- Treating Mac as a scaled-up iPad layout instead of using windows, menus and keyboard commands.

## Output format

When reviewing, list findings as: screen, element, HIG area, observed problem, suggested fix, and severity. When designing, state the platform, the navigation pattern, and the system components used.
