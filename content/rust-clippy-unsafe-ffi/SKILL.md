---
name: rust-clippy-unsafe-ffi
description: >
  Rust lint discipline, writing and auditing unsafe code, and FFI boundaries: repr(C), C strings,
  ownership across the boundary, no unwinding into C, bindgen, cbindgen and Miri. Use when running
  clippy or rustfmt, reviewing an unsafe block or adding C interop, or when the user mentions clippy,
  unsafe, SAFETY comment, FFI, repr(C) or Miri.
---

# Rust clippy, unsafe and FFI

## Purpose

Keep the lint and format baseline strict, keep `unsafe` small and justified, and make every FFI boundary state who owns what. Most FFI bugs are ownership mistakes: freeing memory with the wrong allocator, reading a pointer after its owner dropped it, or unwinding a panic into C.

## When to use

- Setting up or tightening clippy and rustfmt in CI.
- Writing or reviewing any `unsafe` block, `unsafe fn` or `unsafe impl`.
- Exposing Rust to C, or calling C from Rust.
- Running Miri or other tools that check undefined behaviour.

## Core principles

1. **Lints are a gate, not a suggestion.** CI runs the same clippy and fmt commands developers run locally, with warnings denied.
2. **`unsafe` is a claim you must justify.** Every `unsafe` block states the invariant it relies on in a `// SAFETY:` comment.
3. **Keep unsafe small and wrapped.** Expose a safe API around a minimal unsafe core; callers should not need `unsafe` to use the crate.
4. **Ownership crosses the boundary explicitly.** Document who allocates, who frees and which thread may call.
5. **Never unwind into C.** A Rust panic that crosses an `extern "C"` frame is undefined behaviour.

## Lint and format baseline

```bash
cargo fmt --all -- --check
cargo clippy --all-targets --all-features -- -D warnings
cargo test --all-features
```

```rust
// lib.rs or crate root
#![forbid(unsafe_code)]          // for crates that must contain no unsafe
#![warn(clippy::pedantic)]       // opt in per crate; allow specific lints with a reason
#![deny(unsafe_op_in_unsafe_fn)] // every unsafe operation inside an unsafe fn needs its own block
```

- Use `#[expect(lint, reason = "...")]` instead of `#[allow]` when a lint is intentionally silenced; `expect` warns when the lint no longer fires.
- Enable `clippy::undocumented_unsafe_blocks` (a restriction lint) to require `// SAFETY:` comments.
- Check the lint names and levels against your toolchain's clippy docs; some lints move between groups.

## Writing unsafe

```rust
/// Returns the first byte of `slice`.
///
/// # Safety
/// `slice` must be non-empty.
pub unsafe fn first_unchecked(slice: &[u8]) -> u8 {
    // SAFETY: the caller guarantees `slice` is non-empty.
    unsafe { *slice.get_unchecked(0) }
}

// Safe wrapper: the only public entry point.
pub fn first(slice: &[u8]) -> Option<u8> {
    if slice.is_empty() {
        None
    } else {
        // SAFETY: checked non-empty on the line above.
        Some(unsafe { first_unchecked(slice) })
    }
}
```

- Prefer safe std APIs first (for example `get` and `split_first`). Unsafe is justified only for measured needs or FFI.
- Write the `# Safety` section on every `unsafe fn` and the `// SAFETY:` comment on every block.
- Keep the unsafe block as small as possible; do not wrap a whole function body.

## FFI boundary

```rust
#[repr(C)]
pub struct Point {
    pub x: f64,
    pub y: f64,
}

#[unsafe(no_mangle)]     // edition 2024 requires the unsafe attribute wrapper
pub extern "C" fn point_len(p: *const Point) -> f64 {
    let result = std::panic::catch_unwind(|| {
        // SAFETY: the caller passes a valid, aligned pointer or null.
        let Some(p) = (unsafe { p.as_ref() }) else { return 0.0 };
        (p.x * p.x + p.y * p.y).sqrt()
    });
    result.unwrap_or(0.0)  // never let a panic unwind into C
}
```

- `#[repr(C)]` fixes the layout. Without it, Rust may reorder fields.
- Convert strings with `CString` (owned, passed to C) and `CStr` (borrowed from C, must be NUL-terminated). Never pass a Rust `&str` pointer, which is not NUL-terminated.
- Check the Rust edition for attribute syntax (`#[unsafe(no_mangle)]` in edition 2024) and confirm against the reference for your toolchain.

## Ownership across the boundary

- Rust-allocated memory handed to C: `Box::into_raw` out, `Box::from_raw` in a matching `free` function exported from Rust. Never free it with C `free`.
- C-allocated memory handed to Rust: convert with the matching free function from the C library, and copy into Rust-owned data before that call.
- Opaque handles: give C a pointer to an opaque struct, and document which functions take ownership and which only borrow.
- Null pointers: check at every entry point, return an error code or `Option`-style result.
- Threads: state whether functions may be called from any thread. Send and Sync impls on raw pointers are an unsafe claim.

## Generating bindings

- `bindgen` generates Rust declarations from C headers. Pin the header version and check in the generated file or generate in `build.rs` with `rerun-if-changed`.
- `cbindgen` generates C headers from Rust `#[repr(C)]` and `extern "C"` items. Run it in CI and diff the header.
- Review generated code; allowlist only the functions you use.

## Miri and auditing

```bash
rustup +nightly component add miri
cargo +nightly miri test
```

- Miri detects many undefined behaviour cases (invalid pointers, misaligned reads, use after free) in test code. It runs slowly and does not execute FFI calls to real C code.
- Audit: search for `unsafe` regularly and check every hit has a SAFETY comment and a test that exercises it.

## Checklist

- [ ] `cargo fmt --check` and `cargo clippy -D warnings` pass in CI.
- [ ] Every `unsafe` block has a `// SAFETY:` comment naming the invariant.
- [ ] Every `unsafe fn` has a `# Safety` section.
- [ ] FFI types are `#[repr(C)]`, and strings cross as `CString` or `CStr`.
- [ ] Ownership and free functions are documented for each exported pointer.
- [ ] No panic can cross an `extern "C"` boundary.

## Common pitfalls

- `#[allow(clippy::...)]` added to silence a warning without a reason.
- A `SAFETY:` comment that restates the code instead of naming the invariant.
- Freeing Rust memory with `libc::free`, or C memory with `Box::from_raw`.
- Returning a pointer to a local or to a `String` temporary.
- Assuming `bool` and `char` have C-compatible layouts; use `u8` or `c_int` at the boundary.
- Trusting lengths from C without bounds checks before building a slice with `from_raw_parts`.
