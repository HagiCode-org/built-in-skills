---
name: cargo-workspaces
description: >
  Cargo workspaces and project layout: member crates, shared dependencies and metadata, features,
  profiles, build scripts, MSRV, cargo-deny and cargo-audit, and publishing crates in order. Use when
  restructuring a multi-crate Rust project, or when the user mentions Cargo.toml, workspace, features,
  resolver, rust-version, cargo publish or cargo deny.
---

# Cargo workspaces

## Purpose

Keep a multi-crate Rust project consistent: one place for versions and metadata, features that add rather than conflict, and a dependency graph you can audit. Cargo is strict about the workspace root, so most layout mistakes show up as confusing resolver or feature errors.

## When to use

- Creating a new Rust repository with more than one crate.
- Splitting a crate into a library, a binary and shared utilities.
- Adding a dependency, feature flag, build script or release profile.
- Preparing crates for publication, or auditing dependencies for licences and advisories.

## Core principles

1. **The root owns the shared policy.** Versions, lints, profiles and metadata live in `[workspace.package]`, `[workspace.dependencies]`, `[workspace.lints]` and the root `[profile.*]`.
2. **Features are additive.** Enabling a feature must never remove or change behaviour; use features for optional code, not for alternative behaviour that conflicts.
3. **Pin the resolver and the MSRV.** Set `resolver` explicitly and declare `rust-version` so the supported toolchain is known.
4. **Lock files follow the crate type.** Commit `Cargo.lock` for binaries and applications; libraries usually leave it out (check your team's convention).
5. **Audit on every change to the graph.** Licence and advisory checks belong in CI.

## Workspace layout

```toml
# Cargo.toml (workspace root)
[workspace]
resolver = "2"           # or "3" when your toolchain and edition default to it
members = ["crates/core", "crates/cli"]

[workspace.package]
version = "0.3.0"
edition = "2021"
rust-version = "1.75"
license = "MIT"
repository = "https://github.com/example/tool"

[workspace.dependencies]
serde = { version = "1", features = ["derive"] }
thiserror = "2"

[workspace.lints.rust]
unsafe_code = "forbid"

[profile.release]
lto = "thin"
codegen-units = 1
```

```toml
# crates/core/Cargo.toml
[package]
name = "example-core"
version.workspace = true
edition.workspace = true
rust-version.workspace = true
license.workspace = true

[dependencies]
serde.workspace = true
thiserror.workspace = true

[lints]
workspace = true
```

- Each member inherits with `.workspace = true`. Do not repeat versions in members.
- Profiles are read only from the workspace root; profile sections in members are ignored with a warning.
- The version numbers above are examples. Use versions that exist and that your MSRV supports.

## Features

```toml
[features]
default = ["json"]
json = ["dep:serde_json"]
tracing = ["dep:tracing"]
```

- Use `dep:` syntax to keep optional dependency names private.
- Set `default-features = false` on dependencies when the default features pull in more than you need.
- Test feature combinations. `cargo hack` (a third-party tool) runs checks across feature powersets.

## Build scripts

- `build.rs` runs before compilation. Declare what it reads with `cargo:rerun-if-changed=...` to avoid rebuilding on every run.
- Keep build scripts small: generate code or detect system libraries, nothing more.
- Network access in a build script breaks reproducible builds; avoid it.

## MSRV

- Set `rust-version` and test it in CI with that exact toolchain.
- Raising the MSRV is a minor-version change for libraries; announce it in the changelog.

## Auditing

```bash
cargo tree -d                 # duplicate versions in the graph
cargo deny check              # licences, bans, advisories, sources (needs deny.toml)
cargo audit                   # RustSec advisory database
cargo update -p <crate>       # update one dependency, not everything
```

- `cargo deny` needs a `deny.toml` that states the allowed licences and source registries. Check its configuration reference for your version.
- Review new transitive dependencies in each dependency PR, not only the direct one.

## Publishing crates

```bash
cargo package --list -p example-core      # confirm the files in the package
cargo publish --dry-run -p example-core
cargo publish -p example-core
```

- Publish dependencies before the crates that depend on them. Wait for the index to update between steps.
- Path dependencies need a `version` key too, or publishing fails.
- Publishing is permanent: a version cannot be overwritten or deleted, only yanked.

## Checklist

- [ ] Shared versions and metadata are inherited from the workspace root.
- [ ] Every feature is additive and documented.
- [ ] `resolver` and `rust-version` are set explicitly.
- [ ] `cargo deny check` or `cargo audit` runs in CI.
- [ ] `cargo package --list` was reviewed before publishing.

## Common pitfalls

- Declaring `[profile.release]` in a member crate: it is ignored.
- Adding a dependency version in a member that differs from the workspace version: two copies end up in the binary.
- Using a feature to switch behaviour between two incompatible implementations: enabling both breaks the build.
- Forgetting that `default` features are on for downstream users unless they opt out.
- Committing a `target/` directory or a local `.cargo/config.toml` with machine-specific paths.
- Publishing a crate with a path dependency and no version.
