---
name: rust-ownership-lifetimes
description: >
  Rust ownership, borrowing, lifetimes and smart pointers: moves, shared and mutable borrows, lifetime
  annotations, Box, Rc, Arc, RefCell, Cow and when to clone. Use when fixing borrow-checker errors
  such as E0382, E0499, E0502, E0505, E0597 or E0106, or when the user mentions borrow checker,
  lifetime, move, clone, Rc or Arc.
---

# Rust ownership and lifetimes

## Purpose

Design data flow so the borrow checker can prove safety without fighting you. Most borrow errors come from a shape problem: too much data is owned by one place, or a borrow lives longer than its owner. Fix the shape before reaching for `clone` or `Rc`.

## When to use

- The compiler reports E0382, E0499, E0502, E0505, E0506, E0597, E0106 or E0507.
- Choosing between borrowing, owning, cloning and reference counting.
- Designing a struct that holds references or a function that returns one.
- Reviewing code for unnecessary copies or `Rc<RefCell<_>>` tangles.

## Core principles

1. **Each value has one owner.** Ownership decides when a value is dropped.
2. **Many shared borrows or one mutable borrow, never both at once.** Scope the borrow as tightly as the work allows.
3. **Pass borrowed data in, return owned data out.** Functions taking `&str` and `&[T]` are the most flexible.
4. **Lifetimes describe relationships, not durations.** Annotate only when the compiler cannot infer the relation.
5. **Clone deliberately.** A clone is fine for small data or at a boundary; it is a smell inside a loop over large data.

## Workflow

1. Read the full error. Note which variable is moved or borrowed and where the conflicting use is.
2. Shorten the borrow first: move the use before the conflicting borrow, or end the scope with a block.
3. If the data is needed in two owners, decide if it should be shared (`Arc` across threads, `Rc` on one thread) or split into parts.
4. If a function returns something tied to an input, add a lifetime that links the output to that input.
5. Only then consider `clone()`, and make the clone at a clear boundary.

## Moves and borrows

```rust
fn total(items: &[Item]) -> u64 {
    items.iter().map(|i| i.price).sum()
}

fn main() {
    let items = vec![Item { price: 3 }, Item { price: 4 }];
    let sum = total(&items);          // shared borrow, items still owned here
    let moved = items;                 // move: ownership transferred
    println!("{sum} {}", moved.len());
}
```

Typical fixes:

```rust
// E0502: holding a reference into `v` while pushing to it.
let first = v[0];            // copy the value out if it is Copy
v.push(first);

// E0499: two mutable borrows at once. Split the struct instead.
let (left, right) = data.split_at_mut(mid);

// E0507: cannot move out of a borrowed field. Take it or replace it.
let name = std::mem::take(&mut self.name);   // requires Default
let old = self.slot.take();                  // Option::take
```

## Lifetimes

```rust
struct Parser<'a> {
    input: &'a str,   // the struct cannot outlive the string it borrows
}

fn longest<'a>(a: &'a str, b: &'a str) -> &'a str {
    if a.len() >= b.len() { a } else { b }
}
```

- E0106 (missing lifetime specifier) on a function that returns a reference with two reference inputs: add an explicit `'a` that ties the output to the right input.
- E0597 (does not live long enough): the referenced value is dropped at the end of a scope that the reference outlives. Move the owner to an outer scope or return an owned value.
- `'static` means "can live for the whole program", not "is a string literal". Owned `String` values satisfy `'static` when they have no borrows.
- Prefer owned fields in long-lived structs unless a measured copy cost justifies a borrow.

## Smart pointers

| Type | Use when |
| --- | --- |
| `Box<T>` | Single owner, heap allocation, recursive types, trait objects. |
| `Rc<T>` | Shared ownership on one thread. |
| `Arc<T>` | Shared ownership across threads. |
| `RefCell<T>` | Interior mutability on one thread, checked at run time. Panics on a double mutable borrow. |
| `Mutex<T>` / `RwLock<T>` | Interior mutability across threads. |
| `Cow<'a, T>` | Maybe borrowed, maybe owned, decided at run time. |

- `Rc<RefCell<T>>` everywhere usually means the ownership model needs redesign. Prefer passing data explicitly or using indices into a `Vec`.
- Reference cycles with `Rc` leak; use `Weak` for back references.

## Cloning

- `clone()` on `String`, `Vec` or large structs inside a loop is a common performance defect. Borrow instead.
- `Arc::clone(&x)` is cheap and is the intended way to share; it is not a deep copy.
- Use `Cow` when most calls need no copy but some need an owned value.

## Checklist

- [ ] Each function borrows its inputs unless it must own them.
- [ ] Borrows are scoped as narrowly as the work allows.
- [ ] Every `clone()` has a reason that a reviewer can read.
- [ ] No `Rc<RefCell<_>>` without a comment explaining why the graph is shared.
- [ ] Lifetimes on public items are the minimum needed.

## Common pitfalls

- Fighting the borrow checker with `unsafe` or `RefCell` instead of changing the data flow.
- Returning `&str` from a function that builds a `String` locally: return `String`.
- Iterating over `&vec` while mutating `vec` in the loop: collect the changes and apply them after the loop.
- Using `to_owned()` or `to_string()` on every field to silence the compiler.
- Holding a `RefCell` borrow across a call that may borrow it again: a run-time panic.
- Assuming `Copy` for a type that holds a `String` or a `Vec`: those types are never `Copy`.
