---
name: rust-error-handling
description: >
  Rust error handling: Result and Option combinators, the ? operator, thiserror for libraries, anyhow
  for applications, error context and source chains, and a panics policy. Use when designing error
  types, writing fallible functions or reviewing unwrap and expect, or when the user mentions
  thiserror, anyhow, Result, panic or context.
---

# Rust error handling

## Purpose

Make failures explicit, typed where callers need to react, and descriptive where a person will read them. Library code returns structured errors; application code adds context and reports them; panics are reserved for bugs.

## When to use

- Designing the error type of a crate or module.
- Writing a function that can fail, or converting between error types.
- Reviewing `unwrap`, `expect`, `panic!` or indexing that can panic.
- Deciding whether `main` should return `Result`.

## Core principles

1. **Recoverable failures are values.** Use `Result<T, E>`. Use `Option<T>` only when absence is normal and carries no reason.
2. **Libraries expose types; applications expose messages.** Callers of a library must be able to match on the error; a binary only needs to print it well.
3. **Panic means a bug.** A panic is for broken invariants, not for bad input, I/O failure or missing files.
4. **Preserve the cause.** Wrap errors with context and keep the source so the full chain is visible.
5. **Do not stringify errors early.** `format!("{e}")` discards the type and the source.

## Library errors with thiserror

```rust
use std::path::PathBuf;

#[derive(Debug, thiserror::Error)]
#[non_exhaustive]
pub enum ConfigError {
    #[error("cannot read config at {path}")]
    Read {
        path: PathBuf,
        #[source]
        source: std::io::Error,
    },
    #[error("invalid port {0}: must be between 1 and 65535")]
    InvalidPort(u32),
    #[error(transparent)]
    Parse(#[from] toml::de::Error),
}

pub fn load(path: &std::path::Path) -> Result<Config, ConfigError> {
    let text = std::fs::read_to_string(path).map_err(|source| ConfigError::Read {
        path: path.to_path_buf(),
        source,
    })?;
    let config: Config = toml::from_str(&text)?;
    if config.port == 0 || config.port > 65535 {
        return Err(ConfigError::InvalidPort(config.port.into()));
    }
    Ok(config)
}
```

- `#[non_exhaustive]` lets you add variants without a breaking change.
- `#[from]` gives an automatic `?` conversion; use it only when the conversion loses no meaning.
- Check the `thiserror` version in `Cargo.toml` and its docs before relying on attribute details.

## Application errors with anyhow

```rust
use anyhow::{Context, Result};

fn main() -> Result<()> {
    let cfg = load_config("app.toml")
        .context("failed to start: could not load configuration")?;
    run(cfg).context("server stopped unexpectedly")?;
    Ok(())
}
```

- Use `anyhow::Result` at the top of binaries, tests and scripts, where callers do not match on errors.
- Add `.context(...)` at each layer that knows what it was doing. Do not add context that repeats the inner message.
- Use `anyhow::bail!` and `anyhow::ensure!` for one-off checks in application code.
- Do not return `anyhow::Error` from a library's public API.

## Option and Result combinators

- `ok_or` and `ok_or_else` turn `None` into a typed error.
- `map_err` converts the error type at a boundary.
- `and_then` chains fallible steps; `?` is usually clearer for a sequence.
- `unwrap_or_default` and `unwrap_or_else` supply a fallback only when a fallback is correct, not to hide a failure.

## Panics policy

- Use `expect("reason")` instead of `unwrap()` when the value must be present by construction. The message states the invariant.
- Allow `unwrap` in tests and examples. In library code, avoid it unless a comment proves the invariant.
- Indexing (`v[i]`) and integer overflow in debug builds panic; use `get` and checked or saturating arithmetic where input can be large.
- Set `panic = "abort"` only with a reason; it prevents unwinding and any `catch_unwind` cleanup.
- Catch panics at a thread or task boundary when a worker must keep running, and log them.

## Checklist

- [ ] Public functions return `Result` with an error type callers can match on.
- [ ] Error types are `#[non_exhaustive]` when they may grow.
- [ ] Every wrapped error keeps its `source`.
- [ ] `unwrap` and `expect` appear only in tests or behind a stated invariant.
- [ ] Binaries print the full chain (anyhow `{:?}` or an explicit loop over `source()`).

## Common pitfalls

- A single error enum that mixes I/O, parsing and business errors into strings: callers cannot react.
- `Box<dyn Error>` in a library: it hides the type and blocks matching.
- Logging an error and then returning it: the same failure appears twice in logs.
- Using `Option` where the caller needs to know why nothing was found.
- Writing `.map_err(|_| MyError::Unknown)`: the cause is dropped.
- Panicking on user input or on a missing file; these are expected failures.
