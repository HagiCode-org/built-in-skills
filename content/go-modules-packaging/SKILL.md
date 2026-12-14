---
name: go-modules-packaging
description: >
  Manage Go modules and ship Go binaries: go.mod and go.sum hygiene, semantic import versioning, replace and go.work workspaces, vendoring, private modules, build tags, cross-compiling, and release builds.
  Use when creating or changing go.mod, adding or upgrading dependencies, setting up a multi-module workspace, configuring private module access, building for another OS or architecture, or preparing a Go binary release.
---

# Go modules and packaging

## Purpose

Keep dependencies reproducible, module boundaries correct, and release binaries small and predictable. Most module trouble comes from a `replace` left in a published `go.mod`, a major version without its path suffix, or a build that depends on the machine it ran on.

## When to use

- Creating a module, adding or upgrading dependencies, or cleaning up `go.mod` and `go.sum`.
- Publishing a library that reached `v2` or later.
- Developing several modules side by side with `go.work`.
- Building for Linux, Windows, macOS, or ARM from one machine.
- Using private repositories, or vendoring for an offline or audited build.

## Core principles

1. **`go.mod` and `go.sum` are committed and tidy.** Run `go mod tidy` after every dependency change, and review the diff.
2. **Reproducibility comes from the lock, not the machine.** Build with the versions in `go.mod`; do not rely on a local `GOPATH` or a floating `latest`.
3. **Major versions above 1 change the module path.** `example.com/lib/v2` must end with `/v2` in `go.mod` and in import paths. Check the module's own docs when in doubt.
4. **`replace` is for local development, not for publishing.** A `replace` in a library's `go.mod` is ignored by consumers. In an application it is a deliberate, temporary choice; remove it before release.
5. **Use `go.work` for multi-module local work.** Keep it out of version control unless the whole repository is a workspace by design.
6. **Make release binaries deterministic.** Use `-trimpath`, pin the toolchain, and inject version info with `-ldflags -X`.
7. **Check the Go version your build uses.** Read the `go` and `toolchain` lines in `go.mod`; behavior and defaults change between releases, so confirm against the release notes for that version.

## Workflow

1. Confirm the module path and `go` directive: `go mod edit -json` or `head go.mod`.
2. Add a dependency with `go get example.com/dep@vX.Y.Z`, then run `go mod tidy`.
3. Inspect the result: `go list -m all`, `go mod why -m example.com/dep`, and `go mod verify`.
4. For local multi-module work, create a workspace: `go work init ./app ./lib`.
5. Before a release, run `go mod tidy -diff` (Go 1.23+) or `go mod tidy` followed by `git diff`, and `go build ./...` with no `replace` lines pointing at local paths.
6. Build the release artifacts from a clean checkout, and record the commit and version in the binary.

## Snippets

Versioned module and a local replace used only during development:

```bash
# Major version 2 of a library: module path ends with /v2
module example.com/lib/v2

# Local, temporary, never committed for a library release
go mod edit -replace example.com/lib/v2=../lib
go mod edit -dropreplace example.com/lib/v2   # before the release commit
```

Workspace for side-by-side development:

```bash
go work init ./app ./lib
go work use ./tools        # add another module
go build ./app/...         # resolves ../lib from the workspace
```

Private modules and integrity:

```bash
go env -w GOPRIVATE=git.example.internal/*   # skip public proxy and checksum DB
# Prefer a per-host SSH or token setup over embedding credentials in URLs.
go mod verify
```

Cross-compiling a static release binary and embedding a version:

```bash
VERSION=$(git describe --tags --always)
for target in linux/amd64 linux/arm64 windows/amd64 darwin/arm64; do
  os=${target%/*}; arch=${target#*/}
  ext=""; [ "$os" = windows ] && ext=.exe
  CGO_ENABLED=0 GOOS=$os GOARCH=$arch go build -trimpath \
    -ldflags "-s -w -X main.version=$VERSION" \
    -o "dist/app-$os-$arch$ext" ./cmd/app
done
```

Build tags, the modern `//go:build` form only:

```go
//go:build linux && amd64

package sysinfo
```

Vendoring for an offline or audited build:

```bash
go mod vendor            # writes vendor/ and vendor/modules.txt
go build -mod=vendor ./...
```

## Checklist

- [ ] `go mod tidy` leaves no diff; `go.sum` is committed.
- [ ] Major versions of 2 and above use the `/vN` path suffix.
- [ ] No `replace` pointing to a local path or fork remains in a release branch.
- [ ] `go.work` is used for local work only, and is not committed by accident.
- [ ] Release builds use `CGO_ENABLED=0` when the program does not need cgo, and `-trimpath`.
- [ ] Version and commit are injected with `-ldflags -X` and printed by `--version`.
- [ ] Build tags use `//go:build`; no legacy `// +build` lines are added.

## Common pitfalls

- **Forgetting `/v2` in the module path.** Consumers get resolution errors or incompatible types.
- **Dependency upgrades without tests.** Run `go test ./...` after `go get -u`; prefer upgrading one module at a time.
- **Assuming `GOOS`/`GOARCH` cross builds run.** They compile for the target; test on real hardware or with an emulator.
- **Cgo dependencies break cross builds.** A cgo library needs a cross toolchain for the target; check before promising a platform.
- **Committing `vendor/` inconsistently.** If the repository vendors, keep `vendor/modules.txt` in sync with `go.mod` and build with `-mod=vendor` in CI.
- **Retracting versions instead of fixing them.** Use the `retract` directive in the module's `go.mod` for bad releases, so consumers see the reason.
- **Relying on `GOFLAGS` or `GOPROXY` set on one machine.** Record build settings in the release scripts.
- **Mixing `toolchain` and local Go versions silently.** Check `go version` and the `toolchain` line before blaming the code.
