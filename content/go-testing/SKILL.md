---
name: go-testing
description: >
  Write and maintain Go tests with the standard testing package: table-driven tests, subtests, httptest, fakes versus mocks, fuzzing, benchmarks, golden files, and -race and coverage runs.
  Use when adding or fixing Go tests, choosing a test double, testing HTTP handlers, adding fuzz or benchmark functions, or when the user asks about go test, table tests, httptest, fuzzing, golden files, or coverage in Go.
---

# Go testing

## Purpose

Keep Go tests in the standard library style: plain `testing`, table-driven where inputs vary, small fakes over heavy mocks, and automated checks for races and regressions. Tests should fail with a message that tells the reader what was expected.

## When to use

- Adding tests to a new or existing Go package.
- Testing HTTP handlers or clients without a real network.
- Choosing between a hand-written fake, a generated mock, and the real dependency.
- Adding fuzz targets for parsers or decoders, benchmarks for hot code, or golden files for large outputs.

## Core principles

1. **Use the standard `testing` package.** Assertion helpers are optional. Compare with `!=` or `reflect.DeepEqual` (or `cmp.Diff` from `github.com/google/go-cmp`) and report with `t.Errorf` or `t.Fatalf`.
2. **Table-driven tests for many inputs, plain tests for one behavior.** Name each case. Run cases with `t.Run`.
3. **Prefer fakes you write over generated mocks.** A fake is a small struct implementing the interface consumers need. Mocks that assert call order make refactors expensive.
4. **Test the public behavior.** Test through exported functions; use an `_test` package for black-box tests and the same package only when internals must be checked.
5. **Make failures readable.** Print inputs, expected, and got. Use `t.Helper()` in helpers so failures point at the caller.
6. **Keep tests deterministic.** Inject clocks, random sources, and IDs. Avoid `time.Sleep` for synchronization.

## Workflow

1. Write a table of cases with `name`, inputs, and `want`/`wantErr`. Add the failing case first when fixing a bug.
2. Run one package: `go test ./pkg/parse -run TestParse -v`.
3. Add helper functions with `t.Helper()` and `t.Cleanup()` for setup and teardown.
4. For concurrency and shared state, run `go test -race -count=10 ./pkg/...`.
5. Measure coverage with `go test -coverprofile=cover.out ./...` then `go tool cover -func=cover.out`. Use it to find untested branches, not as a target to game.
6. For parsers, add a fuzz target and run it briefly in CI, longer locally.

## Snippets

Table-driven with subtests:

```go
func TestParseSize(t *testing.T) {
    tests := []struct {
        name    string
        in      string
        want    int64
        wantErr bool
    }{
        {name: "bytes", in: "10", want: 10},
        {name: "kilobytes", in: "2k", want: 2048},
        {name: "empty", in: "", wantErr: true},
    }
    for _, tc := range tests {
        t.Run(tc.name, func(t *testing.T) {
            t.Parallel()
            got, err := ParseSize(tc.in)
            if (err != nil) != tc.wantErr {
                t.Fatalf("ParseSize(%q) err = %v, wantErr %v", tc.in, err, tc.wantErr)
            }
            if got != tc.want {
                t.Errorf("ParseSize(%q) = %d, want %d", tc.in, got, tc.want)
            }
        })
    }
}
```

HTTP handler with `httptest`:

```go
func TestGetItem(t *testing.T) {
    svc := &fakeItems{item: Item{ID: "1", Name: "a"}} // hand-written fake
    h := NewHandler(svc)

    req := httptest.NewRequest(http.MethodGet, "/items/1", nil)
    rec := httptest.NewRecorder()
    h.ServeHTTP(rec, req)

    if rec.Code != http.StatusOK {
        t.Fatalf("status = %d, want 200; body %s", rec.Code, rec.Body)
    }
}

type fakeItems struct{ item Item }

func (f *fakeItems) Get(ctx context.Context, id string) (Item, error) { return f.item, nil }
```

Fuzzing and benchmarks:

```go
func FuzzParseSize(f *testing.F) {
    f.Add("10")
    f.Add("2k")
    f.Fuzz(func(t *testing.T, s string) {
        _, _ = ParseSize(s) // must not panic
    })
}

func BenchmarkParseSize(b *testing.B) {
    for b.Loop() { // b.Loop is Go 1.24+; use for i := 0; i < b.N; i++ on older toolchains
        _, _ = ParseSize("2k")
    }
}
```

Golden files: keep expected output under `testdata/`, and regenerate only with an explicit flag:

```go
var update = flag.Bool("update", false, "rewrite golden files")

golden := filepath.Join("testdata", "report.golden")
if *update {
    _ = os.WriteFile(golden, got, 0o644)
}
want, err := os.ReadFile(golden)
if err != nil || !bytes.Equal(got, want) {
    t.Errorf("output differs from %s", golden)
}
```

## Checklist

- [ ] Each table case has a name that explains the behavior it checks.
- [ ] Helpers call `t.Helper()`; cleanup uses `t.Cleanup` or `t.TempDir`.
- [ ] No `time.Sleep` used to wait for goroutines; use channels, `WaitGroup`, or a fake clock.
- [ ] Parallel subtests do not share mutable loop variables on older toolchains.
- [ ] `go test -race ./...` passes.
- [ ] Parsers and decoders have a fuzz target; its seed corpus runs as a normal test.
- [ ] Golden files are updated only through an explicit flag and reviewed in the diff.

## Common pitfalls

- **Mocks that check exact call sequences.** They break on harmless refactors. Assert on outputs or on the final state of a fake.
- **Shared state between subtests.** Each case builds its own fixtures.
- **Forgetting `t.Parallel` safety.** Parallel subtests must not write to shared globals or `os.Setenv` without restoring it.
- **Using `os.Setenv` in parallel tests.** It affects the whole process; use `t.Setenv` in non-parallel tests.
- **Testing unexported details that change often.** Test the contract instead.
- **Coverage as a goal.** 100% coverage with weak assertions proves little.
- **Benchmarks with setup inside the timed loop.** Call `b.ResetTimer()` after setup, or use `b.Loop`, which excludes setup.
- **Comparing structs with unexported fields via `reflect.DeepEqual`.** Use `cmp.Diff` with options when needed.
