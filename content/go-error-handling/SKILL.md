---
name: go-error-handling
description: >
  Design and review error handling in Go: wrapping with %w, errors.Is and errors.As, sentinel versus typed errors, clear messages, panic policy, and errors from goroutines and HTTP handlers.
  Use when writing functions that return errors, adding context to failures, defining error values, reviewing error paths, or when the user asks about Go errors, wrapping, errors.Is, errors.As, panic, or recover.
---

# Go error handling

## Purpose

Make failures explicit, traceable, and testable. Every error should say what operation failed, keep the underlying cause available to callers, and be checked exactly once at the level that can act on it.

## When to use

- Writing any function that can fail.
- Deciding whether a failure should be a sentinel, a typed error, or a plain wrapped error.
- Reviewing code that logs and returns the same error, drops errors, or compares error strings.
- Handling errors in goroutines, background workers, and HTTP handlers.

## Core principles

1. **Return errors; do not panic for expected failures.** Missing files, bad input, and network timeouts are values. Panics are for programmer mistakes and unrecoverable invariant breaks.
2. **Add context once per layer, with `%w`.** Say what this layer was doing: `"load config: %w"`. Do not repeat the lower layer's text or the function name on every level.
3. **Handle an error or return it, not both.** Logging and returning the same error produces duplicate log lines. Log at the boundary (main, handler, worker loop).
4. **Match with `errors.Is` and `errors.As`, never with string comparison.** Strings are not an API.
5. **Compare sentinels by identity through wrapping.** `errors.Is` walks the `Unwrap` chain, so a wrapped sentinel still matches.
6. **Choose the error shape by what callers need.** Sentinel (`ErrNotFound`) when callers only branch. Typed struct when callers need fields. Opaque wrapped error when callers only log.
7. **Never discard an error silently.** If it truly does not matter, write a comment that says why and use `_ =` explicitly.

## Workflow

1. Identify the boundary: which function can decide what to do with the failure (retry, return 404, fall back). Only that layer logs or converts.
2. Wrap at every intermediate return with a short operation description.
3. Define sentinels or types only for failures callers must distinguish. Keep them in the package that produces them, exported as `ErrXxx` (sentinel) or `XxxError` (type).
4. Check the chain with `errors.Is` or `errors.As` at the decision point.
5. Test both the happy path and the wrapped sentinel path (`errors.Is(err, ErrX)` must be true).
6. Run `go vet ./...` and, for lint, `errorlint` or `golangci-lint` with the `errorlint` linter if the project uses it.

## Snippets

Wrap with context and a sentinel:

```go
var ErrNotFound = errors.New("user not found")

func (r *Repo) Get(ctx context.Context, id string) (User, error) {
    row := r.db.QueryRowContext(ctx, `SELECT ... WHERE id = $1`, id)
    var u User
    if err := row.Scan(&u.ID, &u.Name); err != nil {
        if errors.Is(err, sql.ErrNoRows) {
            return User{}, fmt.Errorf("get user %q: %w", id, ErrNotFound)
        }
        return User{}, fmt.Errorf("get user %q: %w", id, err)
    }
    return u, nil
}
```

Typed error for callers that need fields:

```go
type ValidationError struct {
    Field string
    Msg   string
}

func (e *ValidationError) Error() string { return e.Field + ": " + e.Msg }

var ve *ValidationError
if errors.As(err, &ve) {
    http.Error(w, ve.Field, http.StatusBadRequest)
}
```

Joining independent failures (Go 1.20+):

```go
var errs []error
for _, f := range files {
    if err := f.Close(); err != nil {
        errs = append(errs, err)
    }
}
return errors.Join(errs...) // nil when errs is empty
```

## Panic and recover policy

- Library code does not panic on bad input. It returns an error.
- `recover` belongs at process or request boundaries: an HTTP middleware that turns a panic into a 500 and a logged stack, or a worker loop that keeps the service alive. Re-panic or exit for truly unknown state.
- `net/http` recovers panics in handler goroutines by itself, logs them, and closes the connection. Middleware recovery gives a proper 500 and a request ID in the log.
- A panic in a goroutine you started is not recovered by the caller. It crashes the whole program. Recover inside that goroutine if it must survive.

## Checklist

- [ ] Every returned error is either wrapped with `%w` and context, or returned unchanged on purpose.
- [ ] No error is logged and then returned.
- [ ] Callers use `errors.Is` or `errors.As`; no string matching.
- [ ] Each exported sentinel or type has a doc comment saying when it is returned.
- [ ] Goroutine errors reach the caller through a channel, `errgroup`, or a logged boundary.
- [ ] No `panic` on user input or I/O failure.

## Common pitfalls

- **`%v` instead of `%w`.** The chain is cut and `errors.Is` stops matching. Use `%w` for one error; `%w` may appear more than once in Go 1.20+.
- **Comparing with `==` after wrapping.** Use `errors.Is`.
- **Wrapping with the same text at every level.** Produces `open: open: open: permission denied`. Add only new information.
- **Typed nil in an error interface.** A nil `*MyError` returned as `error` is non-nil. Return a literal `nil`.
- **Swallowing `Close` errors on writes.** For files you wrote, check the error from `Close`, since buffered data may fail there.
- **Messages with capitals or trailing punctuation.** Go convention is lowercase, no final punctuation, so messages compose.
- **Exposing internal errors to HTTP clients.** Map them to a status and a safe message; log the full error server-side.
- **Relying on error text in tests.** Assert with `errors.Is` or `errors.As` instead.
