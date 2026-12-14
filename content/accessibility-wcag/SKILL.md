---
name: accessibility-wcag
description: >
  Make web interfaces meet WCAG 2.2 Level AA: semantic HTML, keyboard operation, focus management, names roles and states, color contrast, motion, forms and error messages, correct ARIA use, and testing with axe and screen readers.
  Use when building or reviewing a web page or component for accessibility, fixing an audit finding, or asked whether a UI meets WCAG 2.2 AA.
  Trigger phrases: WCAG, WCAG 2.2, accessibility audit, a11y, screen reader, keyboard navigation, focus visible, ARIA, axe, contrast, 无障碍, 可访问性.
---

# Accessibility to WCAG 2.2 AA

WCAG 2.2 is the web accessibility standard that organizes success criteria under four principles: perceivable, operable, understandable and robust. Level AA is the common target for products. This skill gives the working method. Read the official WCAG 2.2 criteria and Understanding documents at w3.org for exact wording; the criteria numbers below are for orientation.

## When to use

- Building or reviewing a page, component or form for accessibility.
- Triaging an automated or manual audit report.
- Answering whether a product meets WCAG 2.2 AA, which needs a real test, not a score alone.
- Not a substitute for usability testing with disabled users; use both.

## Core principles

1. Use native HTML first. A `button`, `a`, `label`, `select` and `dialog` come with keyboard support, roles and states. Rebuilding them costs more and breaks more.
2. Everything works from the keyboard, in a logical order, with a visible focus.
3. Every control has a name, a role and a state that match what sighted users see.
4. Information is not conveyed by color, position or sound alone.
5. Errors and status changes are described in text and reach assistive technology.

## Semantics and structure

- Use landmarks (`header`, `nav`, `main`, `footer`) and one `h1` per page. Keep the heading levels in order without skipping for looks.
- Lists are lists, tables are tables with headers (`th` with scope), and buttons that navigate are links.
- Provide a meaningful `title` and `lang` on the document.
- Images need alt text that states the purpose; decorative images get empty alt. Complex charts need a text alternative nearby.

## Keyboard and focus

- Every interactive element is reachable with Tab and operable with Enter or Space as its role implies. Arrow keys follow the widget pattern (for example in tabs, menus, listboxes).
- Never remove the focus outline without a replacement that is clearly visible. Use `:focus-visible` to avoid noise for pointer users, and check that the indicator contrasts with its surroundings.
- Focus must not be hidden behind sticky headers or cookie banners (2.4.11 Focus Not Obscured, minimum).
- Dialogs move focus inside when opened, trap it while open, return it to the trigger on close, and close with Escape.
- Skip links let keyboard users bypass repeated navigation.
- Avoid keyboard traps. Test every widget by leaving it with the keyboard only.

## Names, roles and states

- Use the accessible name from visible text first. Set `aria-label` or `aria-labelledby` only when the visible text is not enough, and make the name contain the visible label.
- Use the native state attributes (`disabled`, `checked`, `aria-expanded`, `aria-selected`, `aria-current`) and keep them in sync with the UI.
- Icon-only buttons need a name. Links need a purpose understandable from their text or context (2.4.4).

## Color, contrast and visuals

- Body text needs at least 4.5:1 contrast against its background; large text (18 pt regular or 14 pt bold) needs 3:1.
- Icons, input borders and other non-text parts that convey state need 3:1 against adjacent colors (1.4.11).
- Do not rely on color alone to show errors or selection; add an icon, text or a pattern.
- Text must reflow at 320 CSS pixels wide without horizontal scrolling and must survive 200% zoom and text spacing overrides (1.4.4, 1.4.10, 1.4.12).
- Target size: pointer targets are at least 24 by 24 CSS pixels, with exceptions for inline links and cases where spacing applies (2.5.8).

## Motion

- Moving, blinking or auto-updating content that lasts more than five seconds needs a pause, stop or hide control (2.2.2).
- Respect `prefers-reduced-motion` for non-essential animation, and never flash more than three times per second.

## Forms and errors

- Every input has a visible label associated with it through `label for` or by wrapping. Placeholder text is not a label.
- Give instructions before the field, including formats and required fields.
- On error, identify the field in text, describe the fix, and move focus to the error summary or the first invalid field.
- Do not ask users to re-enter information they already gave (3.3.7 Redundant Entry).
- Authentication must not depend on a cognitive test without an alternative such as paste, password managers or a passkey (3.3.8).
- Announce status messages (saved, sent, count updated) with a live region or a status role without moving focus.

## ARIA: do and don't

- Do use ARIA to fill gaps native HTML cannot cover, such as `aria-expanded` on a custom disclosure.
- Don't add a role to an element that already has the right semantics; a `button role="button"` adds nothing.
- Don't put `aria-hidden="true"` on focusable content or on a container that holds visible text.
- Don't make `div` elements clickable without a role, a tab index and key handlers. Use a `button`.
- Don't use `aria-label` to hide a mismatch between visible text and the name.
- Don't invent roles or attributes; validate against the ARIA specification.

## Testing

1. Run an automated scan (axe-core, or a browser extension or CI integration built on it) on each page and state. Automated tools catch only part of the problems; treat a clean scan as a start.
2. Walk each page with the keyboard only: order, focus, operation, dialogs, menus.
3. Use a screen reader on each main flow: NVDA or JAWS on Windows, VoiceOver on macOS or iOS, TalkBack on Android.
4. Zoom to 200% and 400%, reduce the viewport to 320 CSS pixels, and turn on high contrast or forced colors.
5. Turn on reduced motion and check every animation.
6. Record each failure with the criterion, the element, the steps and the screen reader output.

## Checklist

- Native elements are used where they exist; each page has one `h1` and landmarks.
- All functions work with the keyboard; focus is visible and not obscured.
- Each control has a name, role and state that match the visible UI.
- Text and essential non-text contrast meet the thresholds.
- Forms have labels, instructions and text error messages with focus management.
- Motion can be paused and respects reduced-motion settings.
- Status updates reach assistive technology.
- Automated scan, keyboard walk, screen reader pass and zoom test are all done.

## Common pitfalls

- Adding ARIA to fix something a native element already does.
- Outline removed globally with `outline: none` and nothing put back.
- Custom dropdowns that cannot be used by keyboard or announced.
- Modals that let focus escape to the page behind.
- Placeholder used as the only label.
- Passing an automated scan and calling the product accessible without manual testing.

## Output format

For an audit, list each finding as: WCAG criterion, page or component, element, what fails, how to reproduce, and the suggested fix, with a severity. For a build, state which criteria were checked and which tests were run.
