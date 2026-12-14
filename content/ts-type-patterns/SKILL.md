---
name: ts-type-patterns
description: >
  Apply practical TypeScript type patterns: discriminated unions, constrained generics, satisfies, branded types, narrowing,
  exhaustiveness checks, and runtime validation at trust boundaries with a schema library such as zod. Use when modelling state,
  writing a generic helper, removing any or unsafe casts, or parsing external input. Triggers: discriminated union, satisfies,
  branded type, type guard, narrowing, exhaustive switch, never, zod, z.infer, unknown, as cast, any.
---

# TypeScript Type Patterns

Model data so invalid states cannot be written, and keep the type system honest at the edges where data enters the program.

## When to use

- Modelling a value that has several shapes (loading, ready, failed; or message kinds).
- Writing a generic helper and deciding its constraints.
- Replacing `any`, `as` casts or `!` assertions with something checked.
- Parsing JSON, environment variables, form input or HTTP responses.

## Core principles

- Types describe what the code guarantees. A type that the runtime does not enforce is a lie, so enforce it at the boundary.
- Prefer `unknown` to `any`. `unknown` forces a check before use.
- Casts (`as`) and non-null assertions (`!`) are a claim the compiler cannot verify. Allow them only at a validated boundary, and comment why.
- Keep types readable. Clever conditional types that produce unreadable errors cost more than they save.
- Check the TypeScript version (`npx tsc --version`) before using newer syntax such as `satisfies` (TS 4.9+) and check the schema library version before copying its API.

## Discriminated unions

```ts
type Load<T> =
  | { status: "idle" }
  | { status: "loading" }
  | { status: "ready"; data: T }
  | { status: "failed"; error: Error };

function render<T>(state: Load<T>): string {
  switch (state.status) {
    case "idle": return "";
    case "loading": return "...";
    case "ready": return JSON.stringify(state.data);
    case "failed": return state.error.message;
    default: return assertNever(state);
  }
}

function assertNever(value: never): never {
  throw new Error(`Unhandled case: ${JSON.stringify(value)}`);
}
```

Adding a fifth status makes `assertNever` fail to compile, which is the point.

## Constraints and generics

```ts
function pick<T extends object, K extends keyof T>(obj: T, keys: readonly K[]): Pick<T, K> {
  const out = {} as Pick<T, K>;
  for (const k of keys) out[k] = obj[k];
  return out;
}

function first<T>(items: readonly T[]): T | undefined {
  return items[0]; // undefined is included because of noUncheckedIndexedAccess
}
```

- Constrain only what the body needs. An unconstrained `T` is more reusable than `T extends Record<string, unknown>` without reason.
- Let inference work. Do not annotate type arguments that the compiler infers correctly.

## satisfies and as const

```ts
const routes = {
  home: "/",
  user: "/users/:id",
} as const satisfies Record<string, string>;

type RouteName = keyof typeof routes; // "home" | "user"
```

`satisfies` checks the value against a type without widening it. `as const` keeps literal types. Use both when you want the exact keys and a checked shape.

## Branded types

```ts
declare const brand: unique symbol;
type Brand<T, B extends string> = T & { readonly [brand]: B };

type UserId = Brand<string, "UserId">;

// The only place the cast is allowed: after validation.
function toUserId(raw: string): UserId {
  if (!/^u_[a-z0-9]+$/.test(raw)) throw new Error("invalid user id");
  return raw as UserId;
}
```

## Narrowing

- Use `typeof`, `in`, `instanceof` and discriminant fields before reaching for casts.
- Write a type guard for reusable checks: `function isUser(x: unknown): x is User`.
- Use an assertion function (`asserts x is T`) when code after the call should assume the type.
- Narrow `unknown` in catch blocks: `if (err instanceof Error) ...`.

## Runtime validation at the boundary

```ts
import { z } from "zod";

const Order = z.object({
  id: z.string().min(1),
  qty: z.number().int().positive(),
  note: z.string().optional(),
});
type Order = z.infer<typeof Order>;

export function parseOrder(body: unknown): Order {
  return Order.parse(body); // throws ZodError on invalid input
}

const result = Order.safeParse(input);
if (!result.success) {
  // result.error.issues lists each failing path
}
```

- Parse once, where data enters (HTTP handler, file loader, env reader). Pass the typed value inward.
- Do not write the TypeScript type and a separate validator by hand. Derive one from the other (`z.infer`).
- Check the schema library's version and docs. Its API has changed between major versions.

## Avoid

- `any`: use `unknown` and narrow.
- `!` non-null assertions: handle the undefined case or prove it with a guard.
- `Function`, `Object` and `{}` as types. Use a specific signature, `Record<string, unknown>` or `object`.
- Long `as` chains to force a type through. That means the model is wrong.
- Enums in new code, unless you need one. A `const` object with `as const` plus a union type is simpler; `const enum` is unsafe under `isolatedModules`.

## Checklist

- [ ] Every union has a discriminant and an exhaustive `switch` with a `never` check
- [ ] No `any`; each `as` or `!` has a comment or is removed
- [ ] External input is parsed at the boundary, not trusted
- [ ] Generic constraints are the smallest that compile
- [ ] Public types are reviewed in the emitted `.d.ts`

## Common pitfalls

- Optional properties (`x?: T`) mean "may be missing or undefined" unless `exactOptionalPropertyTypes` is on.
- Widening: `const x = { kind: "a" }` gives `kind: string`. Add `as const` or an annotation.
- Array literals passed to `includes` lose narrowing; use `as const` tuples and a type guard.
- Index access on records returns `T` unless `noUncheckedIndexedAccess` is on.
- Deeply recursive conditional types can hit compiler limits and slow the editor.
