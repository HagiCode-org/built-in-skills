---
name: go-performance
description: >
  Find and fix performance problems in Go programs: profiling with pprof and runtime/trace, reading escape analysis, reducing allocations, comparing benchmarks with benchstat, and tuning the garbage collector.
  Use when a Go service is slow or uses too much memory, when a benchmark needs to prove a change, when reviewing hot-path code for allocations, or when the user mentions pprof, profiling, allocations, escape analysis, benchstat, GOGC, or GOMEMLIMIT.
---

# Go performance

## Purpose

Make Go programs faster and leaner with evidence. Measure first, change one thing, measure again. Most gains come from fewer allocations and fewer repeated conversions on hot paths, not from clever micro-tricks.

## When to use

- A request, job, or CLI is slower than its budget, or its latency tail grows under load.
- Memory use or GC time is high in production or in a benchmark.
- A pull request claims a speedup and needs proof, or a hot function is being rewritten.

## Core principles

1. **Measure before changing code.** Profile with pprof or a benchmark; do not guess the hot spot.
2. **Benchmark what you changed, and control noise.** Run `-count` several times and compare with `benchstat`. A single run is anecdote.
3. **Reduce allocations first.** Allocation pressure drives GC work, which often dominates. `-benchmem` shows allocs per operation.
4. **Optimize the algorithm before the constant factor.** An O(n^2) loop loses to any O(n log n) one, however well tuned.
5. **Keep readability unless the profile justifies the cost.** Note any unsafe or unusual code in a comment with the benchmark it protects.
6. **Check the toolchain.** The compiler, GC, and escape analysis change between Go releases. Re-measure after upgrades; confirm specifics in the release notes.

## Workflow

1. Reproduce: write a benchmark, or add a load test, that matches the real workload shape.
2. Profile CPU and memory:
   ```bash
   go test -run=^$ -bench=BenchmarkParse -benchmem -cpuprofile cpu.out -memprofile mem.out ./pkg/parse
   go tool pprof -http=:8080 cpu.out     # flame graph; use -sample_index=alloc_space for mem.out
   ```
3. For a live service, expose `net/http/pprof` on a localhost-only port and fetch `/debug/pprof/profile?seconds=30`.
4. Check escape analysis for the hot function: `go build -gcflags='-m' ./pkg/parse 2>&1 | grep -i escape`.
5. Change one thing, then compare: `go test -bench=. -benchmem -count=10 > new.txt` and `benchstat old.txt new.txt`.
6. Keep the benchmark in the repository so the next change is measured against it.

## Snippets

Preallocate and reuse buffers on hot paths:

```go
func join(parts []string) string {
    n := 0
    for _, p := range parts {
        n += len(p)
    }
    var b strings.Builder
    b.Grow(n) // one allocation instead of repeated growth
    for _, p := range parts {
        b.WriteString(p)
    }
    return b.String()
}
```

Size maps and slices when the length is known:

```go
index := make(map[string]int, len(items)) // avoids rehashing while filling
out := make([]Result, 0, len(items))      // avoids append growth
```

Reuse short-lived buffers with `sync.Pool` only after a profile shows allocation churn:

```go
var bufPool = sync.Pool{New: func() any { return new(bytes.Buffer) }}

func render(v any) ([]byte, error) {
    buf := bufPool.Get().(*bytes.Buffer)
    defer func() { buf.Reset(); bufPool.Put(buf) }()
    if err := json.NewEncoder(buf).Encode(v); err != nil {
        return nil, err
    }
    return bytes.Clone(buf.Bytes()), nil // copy out; the pooled buffer is reused
}
```

Compare two versions with statistics:

```bash
go test -run=^$ -bench=. -benchmem -count=10 ./... > old.txt
# apply the change
go test -run=^$ -bench=. -benchmem -count=10 ./... > new.txt
benchstat old.txt new.txt   # golang.org/x/perf/cmd/benchstat
```

Execution trace for scheduling and GC pauses:

```bash
go test -run=^$ -bench=BenchmarkServe -trace trace.out ./pkg/server
go tool trace trace.out
```

## GC tuning basics

- Leave `GOGC` at its default until a profile shows GC cost is the problem. Raising it trades memory for fewer collections.
- `GOMEMLIMIT` (Go 1.19+) sets a soft memory ceiling, useful in containers so the GC works harder before the OOM killer acts. Set it below the container limit, for example 80-90 percent, and verify with load.
- `runtime/debug.SetMemoryLimit` is the in-process equivalent.
- Read `GODEBUG=gctrace=1` output before tuning. Do not change several knobs at once.

## Checklist

- [ ] A benchmark or load reproduction exists and matches the real workload.
- [ ] The change was measured with `-benchmem -count` and compared with `benchstat`.
- [ ] Allocations per operation are known before and after.
- [ ] Escape analysis was checked for the function that changed.
- [ ] Hot-path code keeps its readable form unless the gain is proven and recorded.
- [ ] Profiling endpoints are not reachable from the public network.

## Common hot spots

- **String concatenation in loops.** Use `strings.Builder` with `Grow`.
- **Repeated `[]byte` and `string` conversions.** Each conversion copies; keep one form on the hot path.
- **`fmt.Sprintf` in tight loops.** Use `strconv` or `Builder` writes.
- **Maps with no size hint.** Rehashing costs show up in profiles.
- **Interface boxing and reflection.** `any` arguments allocate; reflection-based JSON is slower than generated or streaming code. Consider the encoder you already use before adding a library, and benchmark it.
- **Large `defer` counts in tight loops.** Measure; move the work into a helper if the profile points there.
- **Pointers in large slices.** They increase GC scan work; value slices can reduce it when elements are small.

## Common pitfalls

- **Benchmarks that optimize the result away.** Store results in a package-level sink variable.
- **Timing setup inside the loop.** Use `b.ResetTimer()` or `b.Loop` (Go 1.24+).
- **Profiling a debug build or a cold process.** Warm up, and profile under realistic load.
- **Single-run comparisons.** Noise in laptops and CI is larger than many gains; use `-count` and `benchstat`.
- **Pool misuse.** `sync.Pool` objects may be dropped at any GC; never rely on them to hold state.
- **Copying large structs by value in hot loops.** Pass pointers when the struct is big and the callee does not need a copy.
- **Assuming a faster micro-benchmark is faster in production.** Confirm with a load test or a production-like profile.
