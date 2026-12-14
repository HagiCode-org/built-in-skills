---
name: go-concurrency
description: >
  Build and review concurrent Go code: goroutines, channels, sync primitives, context cancellation, errgroup, bounded worker pools, data races with the race detector, goroutine leaks, and graceful shutdown.
  Use when adding go statements, channels, mutexes, or background workers, when a Go program hangs, leaks goroutines, or shows data races, or when the user mentions goroutine, channel, errgroup, context cancel, worker pool, race detector, or graceful shutdown.
---

# Go concurrency

## Purpose

Write concurrent Go where every goroutine has an owner, a stop condition, and a way to report errors. Most concurrency bugs in Go come from goroutines that outlive their caller, unbounded fan-out, and shared memory without a clear owner.

## When to use

- Adding `go` statements, channels, `sync` primitives, or timers.
- Building fan-out or pipeline code, or a background worker that runs with the service.
- Debugging a hang, a leak (goroutine count keeps growing), a race report, or a shutdown that never finishes.

## Core principles

1. **Every goroutine must have a defined exit.** Before writing `go f()`, answer: what stops it, and who waits for it.
2. **Share memory by communicating, or guard it, but name the owner.** One goroutine owns a value; others send requests or take a lock. Document which mutex guards which field.
3. **Pass `context.Context` to every blocking operation.** Select on `ctx.Done()` wherever you send or receive.
4. **Bound concurrency.** Fan-out without a limit turns a burst into resource exhaustion. Use a semaphore, `errgroup.SetLimit`, or a fixed worker pool.
5. **Return errors through the structure, not logs.** Use `errgroup` or an error channel and cancel the group on the first failure.
6. **Close channels from the sender, once.** Receivers never close. Closing a closed channel or sending on a closed one panics.
7. **Run the race detector in tests.** `go test -race` finds real races that rarely show in ordinary runs.

## Workflow

1. Draw the lifetime: who starts the goroutine, what cancels it, who waits for it to finish.
2. Choose the shape: `errgroup` for "run N tasks, fail on first error"; worker pool for steady queues; mutex for small shared state; channel for handoff.
3. Implement with a context and a `WaitGroup` or `errgroup` so the function does not return while work is running.
4. Add a test that cancels early and checks that the function returns promptly.
5. Run `go test -race -count=20 ./pkg/...` on the affected packages. Investigate every race report; do not suppress them.
6. Check for leaks with `goleak` in `TestMain` (`go.uber.org/goleak`) or by comparing `runtime.NumGoroutine` before and after.

## Snippets

Bounded parallel work with cancellation (`SetLimit` exists in `golang.org/x/sync/errgroup` from 2022 onward; check the module version):

```go
g, ctx := errgroup.WithContext(ctx)
g.SetLimit(8)
for _, url := range urls {
    g.Go(func() error {          // per-iteration loop variable needs go 1.22+ in go.mod
        return fetch(ctx, url)
    })
}
if err := g.Wait(); err != nil {
    return fmt.Errorf("fetch all: %w", err)
}
```

Worker that stops on cancellation and closes its output once:

```go
func produce(ctx context.Context) <-chan Item {
    out := make(chan Item)
    go func() {
        defer close(out) // sender closes, exactly once
        for {
            item, ok := next()
            if !ok {
                return
            }
            select {
            case out <- item:
            case <-ctx.Done():
                return
            }
        }
    }()
    return out
}
```

Guarded state with a documented owner:

```go
type Cache struct {
    mu sync.RWMutex // guards entries
    entries map[string]string
}

func (c *Cache) Get(k string) (string, bool) {
    c.mu.RLock()
    defer c.mu.RUnlock()
    v, ok := c.entries[k]
    return v, ok
}
```

## Shutdown pattern

1. Cancel a root context on SIGINT or SIGTERM (`signal.NotifyContext`).
2. Stop accepting new work (close listeners, stop producers).
3. Wait for in-flight work with a `WaitGroup` or `errgroup`, bounded by a deadline (`context.WithTimeout`).
4. For HTTP, call `srv.Shutdown(ctx)` with a timeout, not `Close`, so in-flight requests finish.

## Checklist

- [ ] Each `go` statement has a stop condition and a waiter.
- [ ] Every blocking send or receive also selects on `ctx.Done()`, or is provably non-blocking.
- [ ] Concurrency is bounded by an explicit limit.
- [ ] Channels are closed by their only sender, exactly once.
- [ ] Mutex-guarded fields are documented; locks are not held across channel operations or I/O.
- [ ] `go test -race` passes on the package.

## Common pitfalls

- **Loop variable capture.** In Go 1.21 and earlier, `go func() { use(v) }()` inside a loop shares `v`. Go 1.22+ fixes this for modules that declare `go 1.22` or later; check `go.mod`.
- **Goroutine leak on unbuffered send.** A goroutine sends to a channel nobody reads after an early return. Use a buffered channel sized for the sends, or select on the context.
- **`sync.WaitGroup.Add` after `Wait` starts.** Call `Add` before starting the goroutine, not inside it.
- **Copying a mutex or WaitGroup.** Pass pointers; `go vet` reports copies.
- **Holding a lock while calling out.** Callbacks or I/O under a lock cause deadlocks and latency spikes.
- **Ignoring `time.After` in loops.** Each call allocates a timer that lives until it fires; use `time.NewTimer` and `Stop`, or reuse one timer.
- **Treating `sync/atomic` as a general fix.** It fixes single-word counters and flags. Multi-field invariants need a mutex or a single owner.
- **Assuming a race did not happen because tests pass.** Absence of a failure is not proof; run with `-race`.
