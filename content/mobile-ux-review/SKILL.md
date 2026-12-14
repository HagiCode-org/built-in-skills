---
name: mobile-ux-review
description: >
  Review the user experience of a mobile app: touch targets, one-hand reach, navigation depth, empty, loading and error states, gestures, offline behavior, permission prompts, perceived performance and accessibility.
  Use when asked to review, audit or critique a mobile screen or flow, before a release, or when users report that the app is hard to use on a phone.
  Trigger phrases: mobile UX review, app review, touch target, one-hand reach, permission prompt, offline mode, mobile usability, 移动端体验审查, 手机体验.
---

# Mobile UX review

A mobile UX review checks whether a real person can complete the app's main tasks on a phone, in motion, with one hand, on a slow network, and with system settings they chose. This skill gives the review method and the checklist. It assumes the design system is already known; if it is not, read the platform skill for that system first.

## When to use

- Reviewing a screen, a user flow, or a whole app before release.
- Investigating reports such as "the button is hard to press", "I got lost", or "it froze on the train".
- Auditing a redesign against the previous version.
- Not for visual polish alone or for backend performance; this review is about the user's path through the app.

## Core principles

1. Test the task, not the screen. Start from the user's goal (book a table, send a file) and walk it end to end.
2. Assume the worst context: one hand, bright sun, a bumpy train, weak signal, a large system font, and a half-attention glance.
3. Every state must have a design: loading, empty, partial, error, offline, success, and no permission.
4. Feedback is required for every action. If a tap has no visible or audible response within a moment, the user taps again.
5. Ask for things at the right moment, with a reason, and never trap the user in a prompt they cannot leave.

## Workflow

1. Define the three to five top tasks and the target user for each.
2. Walk each task on a real phone, in portrait, one-handed, at the default and the largest system text size.
3. For each step, record the number of taps, where the thumb has to reach, and what feedback appears.
4. Turn the task on again with the network off, in airplane mode, and on a slow connection.
5. Check permission prompts by revoking the permission and re-entering the flow.
6. Run a screen reader pass on the same tasks.
7. Write findings with severity and a suggested change, then re-test the fixed flow.

## Touch targets and reach

- Interactive elements meet the platform minimum size (the Material reference is 48 dp; the Apple reference is 44 by 44 points) and have spacing so that a tap does not hit a neighbor.
- Primary actions sit in the bottom third of the screen on tall phones, or in a bottom bar, so that one hand can reach them.
- Do not put destructive actions next to frequent ones. Confirm or undo destructive actions.
- Avoid targets that exist only as small icons without a label.

## Navigation depth

- Count the taps from the home screen to each top task. Three taps is a useful warning level, not a law; more needs a reason.
- Keep top-level destinations visible and stable. The back action must go where the user expects.
- Do not hide primary features behind a long-press or a swipe that has no visible hint.
- Confirm that deep links and notifications land on a screen with a way back.

## States

- Loading: show structure (skeleton or placeholder) for anything that takes more than a moment; use a progress indicator for long work with a cancel option when possible.
- Empty: explain what the screen is for and give one clear next action.
- Error: say what happened in plain words, what the user can do now, and keep their input.
- Offline: show what still works, what is cached, and what will sync later. Queue user actions instead of discarding them.
- Partial: a failed image or section should not blank the whole screen.

## Gestures

- Swipe actions need a visible alternative button or a hint for first use.
- Pull to refresh works only where the content can be refreshed; show when it last updated.
- Avoid gestures that conflict with system gestures (screen edges for back, the home indicator area).

## Permissions

- Request a permission when the feature needs it, with a short explanation shown before the system prompt.
- Make the feature usable or explain the limitation when the user says no.
- For "don't ask again", provide a route to system settings and a note on what changes.
- Do not ask for location, contacts, photos or notifications at first launch without a reason tied to a task.

## Perceived performance

- Show the response to a tap immediately (pressed state, optimistic update where safe).
- Keep the first screen usable before all data arrives.
- Avoid layout shifts while content loads; reserve space for images.
- Animations should be short; drop or shorten them when the system reduces motion.

## Accessibility

- Every control has a label a screen reader can read in a sensible order.
- Text scales with the system setting and does not clip at the largest size.
- Color is never the only signal for state or error.
- Contrast meets WCAG AA for text and essential icons.
- Focus and announcements follow the screen change, for example when an error appears.

## Checklist

- Top tasks complete one-handed without a precise thumb stretch.
- Every tap target meets the minimum size and has spacing.
- Back navigation is predictable and never loses entered data without warning.
- Loading, empty, error and offline states exist for each data screen.
- Permission prompts appear in context and have a fallback.
- Gestures have visible alternatives.
- Large text and screen reader passes are clean for each top task.
- Performance feels responsive: taps respond at once, layouts do not jump.

## Common pitfalls

- Reviewing only on the designer's large test device with a fast network.
- Treating the empty state as a blank screen.
- Showing a generic "Something went wrong" with no next step.
- Asking for all permissions on the first launch.
- Making the offline behavior a surprise: data disappears when the network drops.

## Output format

List findings in a table or list with: task, step, problem, evidence (screenshot, recording or observed behavior), severity (blocker, major, minor), and suggested change. End with the tasks that passed and the test conditions used.
