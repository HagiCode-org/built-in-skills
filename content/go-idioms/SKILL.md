---
name: go-idioms
description: >
  Write and review idiomatic Go: package layout, naming, small interfaces defined by the consumer, zero-value design, composition, generics, and context use. Also covers gofmt, go vet and staticcheck.
  Use when writing new Go code, reviewing a Go diff, refactoring a Go package, or when the user asks for idiomatic, clean, or "Go way" code, or mentions golint, staticcheck, or API design in Go.
---

# Go idioms

## Purpose

Produce Go that reads like the standard library: plain, explicit, and small in surface area. The goal is code a reviewer can follow in one pass, not code that demonstrates cleverness.

## When to use

- Designing a new package or exported API.
- Reviewing a Go change for naming, interface, or structure problems.
- Refactoring code that copies Java, C#, or Python habits into Go (deep class hierarchies, getters everywhere, `I` prefixes on interfaces, one-method wrapper layers).

## Core principles

1. **Accept interfaces, return concrete types.** Parameters take the narrowest interface the function needs. Constructors return the struct pointer, so callers can use every method.
2. **Define interfaces where they are used.** The consumer declares the interface it needs. Do not ship a large `Repository` interface next to its only implementation.
3. **Make zero values useful.** `var b bytes.Buffer` and `var mu sync.Mutex` work without a constructor. Design types so the zero value is a valid, empty state.
4. **Prefer composition over inheritance.** Embed or hold small types. Embedding promotes methods, so embed only when the promoted API is what you want.
5. **Keep names short and unstuttered.** The package name is part of the identifier: `http.Client`, not `http.HTTPClient`; `user.New`, not `user.NewUser`. Package names are lowercase, singular, with no underscores or `util`/`common` catch-alls.
6. **Context is the first parameter.** Name it `ctx`. Never store a context in a struct field; pass it down the call chain.
7. **No abstraction before the second use.** A function with one caller and one implementation is not a seam. Copy small code once; extract on the third repetition.
8. **Exported means supported.** Every exported identifier is a promise. Keep the surface minimal and document it.

## Workflow

1. Check the module's Go version in `go.mod` (the `go` directive). Language features such as generics (1.18), per-iteration loop variables (1.22), and newer library functions depend on it. Read the release notes of the version in use when unsure.
2. Sketch the exported API first: types, constructors, and the interfaces that consumers need.
3. Write the implementation, then delete any exported name that no caller needs.
4. Run the tools before review:
   ```bash
   gofmt -l -w .
   go vet ./...
   staticcheck ./...        # or golangci-lint run, if the project uses it
   ```
5. Re-read the diff for naming, error paths, and whether each interface has at least two real callers or a real test double.

## Snippets

Consumer-side interface, concrete return:

```go
// In the package that uses the store, not in the store package.
type ItemGetter interface {
    Get(ctx context.Context, id string) (Item, error)
}

type Service struct{ items ItemGetter }

func NewService(items ItemGetter) *Service { return &Service{items: items} }
```

Useful zero value:

```go
type Counter struct {
    mu sync.Mutex
    n  map[string]int // lazily allocated in Inc; nil reads are safe
}

func (c *Counter) Inc(key string) {
    c.mu.Lock()
    defer c.mu.Unlock()
    if c.n == nil {
        c.n = make(map[string]int)
    }
    c.n[key]++
}
```

Generics only where the type parameter removes real duplication:

```go
func Keys[K comparable, V any](m map[K]V) []K {
    out := make([]K, 0, len(m))
    for k := range m {
        out = append(out, k)
    }
    return out
}
```

## Checklist

- [ ] `gofmt`, `go vet`, and `staticcheck` (or the project's linter) are clean.
- [ ] Exported names are minimal, documented, and not stuttering with the package name.
- [ ] Interfaces are small, declared by the consumer, and not created for a single implementation.
- [ ] The zero value of each new type is usable, or the constructor is the only entry point and is documented.
- [ ] `ctx` is the first parameter and is not stored in a struct.
- [ ] No `util`, `common`, or `helpers` package was added.
- [ ] Generics are used only where a concrete type would duplicate code.

## Common pitfalls

- **Getter and setter boilerplate.** Export the field when it has no invariant to protect.
- **Pointer receivers mixed with value receivers.** Pick one per type; mixing them makes method sets surprising. Use pointer receivers when the method mutates or the struct is large.
- **Nil interface trap.** A typed nil pointer stored in an interface is not `== nil`. Return a literal `nil` for "no value".
- **`init()` with side effects.** Prefer explicit constructors; `init` runs at import time and is hard to test.
- **Global mutable state.** Pass dependencies explicitly.
- **Interface pollution.** Creating `IUserService` plus `UserService` for one implementation adds indirection with no seam.
- **Ignoring `gofmt` differences in CI.** Run `gofmt -l` and fail the build if it prints anything.
