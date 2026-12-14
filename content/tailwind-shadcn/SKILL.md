---
name: tailwind-shadcn
description: >
  Build UI with Tailwind CSS and shadcn/ui: utility conventions, design tokens as CSS variables, component composition, variants with cva, dark mode, accessibility, and how to avoid unreadable class lists.
  Use when adding or changing components in a React or Next.js style project that uses Tailwind, when adding a shadcn/ui component, or when a component's class names have become hard to maintain.
  Trigger phrases: Tailwind CSS, shadcn, shadcn/ui, cva, class variance authority, cn helper, design tokens CSS variables, dark mode Tailwind, 样式类名.
---

# Tailwind CSS and shadcn/ui

Tailwind CSS provides utility classes; shadcn/ui is a collection of component source files that you copy into your repository and own. Together they work well when design tokens live in CSS variables, components are small and composed, and variants are explicit. Before writing code, read the project's Tailwind version from `package.json` and check the matching docs: Tailwind v3 used a JavaScript config file, while v4 configures the theme in CSS. shadcn/ui's generated code and CLI commands also change over time, so read `components.json` and the existing components first.

## When to use

- Adding a component or screen to a project that uses Tailwind and shadcn/ui.
- Adding a shadcn/ui component with its CLI, or editing a copied component.
- Setting up light and dark themes through tokens.
- Cleaning up a component whose class string is long, repeated or contradictory.
- Not for projects that use another component library exclusively; follow that library.

## Core principles

1. Tokens first. Colors, radii and fonts are named theme values (`bg-background`, `text-muted-foreground`, `rounded-md`), never raw hex in components.
2. Own the components. A shadcn/ui component is your code once copied; edit it deliberately and keep its accessibility behavior.
3. Variants over conditionals. Express visual options as a small, typed set of variants, not as scattered ternaries.
4. Compose, don't configure. Build pages from components with clear props, not from one-off class strings repeated across files.
5. Accessibility is inherited, so keep it. Do not strip the focus ring, roles or keyboard handling that the primitives provide.

## Utility conventions

- Use the scale: spacing, sizes and radii from the theme (`p-4`, `gap-2`, `rounded-lg`) instead of arbitrary values such as `w-[347px]`. Arbitrary values are a signal to add a token or a component.
- Use responsive prefixes mobile-first: base classes for small screens, `md:` and `lg:` to extend.
- Use state variants for interaction: `hover:`, `focus-visible:`, `disabled:`, `aria-expanded:` or the data-attribute variants the component exposes.
- Order classes in a consistent way (a formatter plugin helps) and keep one line per concern when a string grows long.
- Avoid `@apply` for routine styling; reserve it for a small number of base rules.

## Design tokens and CSS variables

- shadcn/ui defines semantic variables such as background, foreground, primary, primary-foreground, muted, accent, destructive, border, input and ring. Keep the names and add project tokens with the same pattern.
- Each semantic token has a light and a dark value in the stylesheet. Map them into the Tailwind theme so utilities like `bg-primary` read them.
- Add a new token only when a role repeats; a one-off color belongs to the component's variant.
- Keep the token source in one stylesheet and document what each role is for.

## Components and variants

- Use `cva` (class-variance-authority) to define base classes, variants and default variants. Type the props from the variant definition so invalid combinations fail at compile time.
- Use the `cn` helper (clsx plus tailwind-merge) to combine base classes, variant classes and a caller's `className`, so later classes win predictably.
- Forward `ref` and spread remaining props on the root element so callers can extend it.
- For polymorphic rendering (a button that acts as a link), use the composition mechanism the primitive provides (for example an `asChild` prop built on a slot) rather than duplicating the markup.
- Keep components small. When a component needs many props for layout, consider composing smaller pieces.

## Adding a shadcn/ui component

1. Read `components.json` for the style, base color, and the aliases for the component directory and utilities.
2. Add the component with the CLI the project uses, then open the generated file.
3. Check that the imports and the path aliases match the project.
4. Adjust variants and tokens in the file, not in each usage.
5. Test keyboard use and focus with the component in place.

## Dark mode

- Use the class strategy (a `dark` class on the root) or the system preference, matching how the project switches themes. Do not mix the two.
- Because colors come from tokens, dark mode is a change of token values. Components should not contain `dark:` overrides for colors that a token already covers.
- Check images, shadows and borders in dark mode; they often need their own treatment.

## Accessibility

- Keep the focus indicator (`focus-visible:ring` or equivalent). Do not add `outline-none` without a visible replacement.
- Keep contrast at WCAG AA for text and essential UI boundaries in both themes.
- Give icon-only buttons an accessible label with `sr-only` text or an `aria-label`.
- Keep the primitive's roles and keyboard behavior; test menus, dialogs and popovers with the keyboard.

## Avoiding class soup

- If a class string exceeds a readable line or repeats across files, extract a component or a variant.
- Do not style a shadcn/ui component by overriding every base class at the call site; add a variant to the component.
- Remove contradictory classes (`p-2 p-4`) and classes that the variant already sets.
- Prefer layout components (stack, grid, container) over repeated flex and gap strings.

## Workflow

1. Read the project's Tailwind version, `components.json`, the token stylesheet and two similar components.
2. Find an existing component or variant that fits before creating a new one.
3. Add or extend variants with `cva`, using tokens for every color and size.
4. Compose the screen from components; keep page-level classes to layout only.
5. Check both themes, the responsive breakpoints, and keyboard focus.
6. Run the project's lint and type check, then a visual check in the browser.

## Checklist

- No raw hex colors or arbitrary values in components unless a token is missing and the gap is noted.
- Variants are defined with `cva` and typed.
- `cn` merges class names; callers can pass `className`.
- Focus is visible in both themes.
- Dark mode works through tokens.
- Icon-only controls have names.
- No duplicate or contradictory classes remain.

## Common pitfalls

- Pasting a shadcn/ui component and then forking its styles in every usage.
- Using `dark:` overrides on every element instead of changing tokens.
- Removing `focus-visible` styles because they look heavy.
- Building a Tailwind v4 project with v3 config assumptions, or the reverse.
- Generating long, unstructured class strings instead of extracting variants.

## Output format

When reporting a change, list the components added or edited, the tokens and variants used or introduced, the Tailwind version assumed, and the checks run (lint, types, both themes, keyboard focus).
