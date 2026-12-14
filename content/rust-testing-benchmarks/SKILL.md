---
name: rust-testing-benchmarks
description: >
  Testing and measuring Rust code: unit, integration and doc tests, property tests with proptest,
  criterion benchmarks, black_box and basic profiling. Use when adding Rust tests, writing a benchmark
  or investigating a slow function, or when the user mentions cargo test, doc test, proptest,
  criterion, cargo bench or flamegraph.
---

# Rust testing and benchmarks

## Purpose

Prove that Rust code behaves as documented and measure performance claims before acting on them. Put each kind of test where Cargo runs it, use property tests for input spaces, and benchmark with a harness that controls for the compiler and the machine.

## When to use

- Adding tests to a new or existing crate.
- Deciding between a unit test, an integration test, a doc test or a property test.
- Writing or reviewing a benchmark, or deciding whether a change is faster.
- Profiling a slow function or a high-allocation path.

## Core principles

1. **Test the public contract.** Integration tests use the crate as a user would; unit tests cover private logic that is hard to reach otherwise.
2. **Documentation examples are tests.** Doc tests run with `cargo test` and keep examples honest.
3. **Generate inputs, do not enumerate them by hand.** Property tests find edge cases you did not think of.
4. **Measure in release mode with a harness.** Ad hoc `Instant::now()` timing in debug builds proves nothing.
5. **Profile before optimizing.** Measure the hot path, change one thing, measure again.

## Where tests live

| Kind | Location | Runs with |
| --- | --- | --- |
| Unit | `#[cfg(test)] mod tests` in the source file | `cargo test` |
| Integration | `tests/*.rs` (each file is a separate crate) | `cargo test` |
| Doc | `///` examples on public items | `cargo test --doc` |
| Benchmark | `benches/*.rs` with `harness = false` | `cargo bench` |

```rust
/// Parses a comma-separated list of positive integers.
///
/// ```
/// # use example::parse_ids;
/// assert_eq!(parse_ids("1,2,3").unwrap(), vec![1, 2, 3]);
/// ```
pub fn parse_ids(input: &str) -> Result<Vec<u32>, std::num::ParseIntError> {
    input.split(',').map(|s| s.trim().parse()).collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn rejects_negative_numbers() {
        assert!(parse_ids("-1").is_err());
    }

    #[test]
    #[should_panic(expected = "index out of bounds")]
    fn documents_a_panic() {
        let v: Vec<u32> = vec![];
        let _ = v[0];
    }
}
```

- Tests may return `Result<(), E>` and use `?`, which gives a readable failure.
- Mark slow tests with `#[ignore]` and run them explicitly with `cargo test -- --ignored`.
- Integration tests see only the public API. Put shared helpers in `tests/common/mod.rs`, not in `tests/` directly, so Cargo does not build them as a test crate.

## Property-based tests

```rust
use proptest::prelude::*;

proptest! {
    #[test]
    fn round_trip_preserves_ids(ids in proptest::collection::vec(0u32..1_000_000, 0..50)) {
        let text = ids.iter().map(|i| i.to_string()).collect::<Vec<_>>().join(",");
        prop_assert_eq!(parse_ids(&text).unwrap(), ids);
    }
}
```

- Use properties that are always true: round trips, idempotence, ordering invariants, equivalence with a simple reference implementation.
- When a case fails, proptest saves a minimal regression seed. Commit that file so the case stays covered.
- Keep ranges realistic; a property that only fails on impossible inputs wastes time.

## Benchmarks

```toml
[dev-dependencies]
criterion = "0.5"   # check the latest version and its docs before adding

[[bench]]
name = "parse"
harness = false
```

```rust
use criterion::{black_box, criterion_group, criterion_main, Criterion};

fn bench_parse(c: &mut Criterion) {
    let input = "1,2,3,4,5,6,7,8,9,10";
    c.bench_function("parse_ids", |b| {
        b.iter(|| parse_ids(black_box(input)))
    });
}

criterion_group!(benches, bench_parse);
criterion_main!(benches);
```

- `std::hint::black_box` stops the optimiser from deleting the work or folding constants. Wrap inputs and, when needed, outputs.
- Run `cargo bench` on a quiet machine. Compare against a saved baseline rather than a single number.
- Criterion's API has changed between major versions; check the version's documentation.

## Profiling basics

1. Build with debug symbols in release: set `[profile.release] debug = "line-tables-only"` temporarily, or use a dedicated profile.
2. Record a profile: `perf record -g ./target/release/app` on Linux, then `perf report`.
3. Render a flamegraph with `cargo flamegraph` (a third-party tool) or from `perf script`.
4. Look at self time at the top of the flamegraph, then at allocation counts if memory is the issue.
5. Change one thing, re-run the benchmark, keep the change only with a measured win.

## Checklist

- [ ] Public behaviour has an integration test or a doc test.
- [ ] Every bug fix has a regression test that failed before the fix.
- [ ] Property tests state invariants, and their regression files are committed.
- [ ] Benchmarks run in release mode and use `black_box` on inputs.
- [ ] Performance claims cite a before and after measurement.

## Common pitfalls

- Timing code in a debug build and drawing conclusions about release performance.
- Benchmarks that measure setup code (allocating the input inside the timed closure) instead of the operation.
- Doc tests that never compile because the crate is not in scope; use `# use crate_name::...;` lines.
- Tests that write to a fixed path in the working directory; use `tempfile` for unique paths.
- Sleeping in tests to wait for threads; use channels or joins.
- Optimizing a function that the profile shows is 2 percent of the run time.
