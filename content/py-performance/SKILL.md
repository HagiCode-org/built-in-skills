---
name: py-performance
description: >
  Profile and speed up Python code: measure first, use cProfile, pstats and py-spy, fix algorithms and data structures, reduce
  allocations, use caching, vectorise with NumPy, apply multiprocessing, and decide when a native extension is worth it. Use when
  a Python program is slow, a job misses its time budget, or someone proposes an optimisation without numbers. Triggers: slow
  python, profile, cProfile, py-spy, hotspot, optimise, benchmark, numpy vectorise, lru_cache, memory, speed up.
---

# Python Performance

Find the real bottleneck with a measurement, fix the largest cost first, and measure again. Most slowness comes from the algorithm or the I/O pattern, not from the interpreter.

## When to use

- A program or request is slower than its budget.
- Someone proposes a rewrite, a native extension or a clever trick without evidence.
- A batch job grows super-linearly with input size.
- Memory use climbs and the cause is unclear.

## Core principles

- Measure before changing code. Intuition about hot spots is usually wrong.
- Benchmark with realistic input, on the Python version you deploy. Check the interpreter's release notes for speed changes between versions.
- Optimise the biggest cost first. Speeding up a function that takes 2 percent of the time cannot give more than 2 percent.
- Keep the readable version unless a measured win justifies the complexity. Record the before and after numbers in the change.

## Workflow

1. Define the goal and a benchmark with a realistic input and a repeatable command.
2. Measure the baseline. Repeat runs and keep the minimum or median.
3. Profile to find the hot path.
4. Change one thing, most expensive first.
5. Re-measure with the same input and command. Keep the change only if it wins.
6. Add a guard: a benchmark or a budget test, so the regression shows up later.

## Measuring

```bash
python -m cProfile -o run.prof -m mypkg.cli input.txt
python -m pstats run.prof               # then: sort cumtime, stats 20
python -m cProfile -s cumtime -m mypkg.cli input.txt | head -40

py-spy record -o profile.svg -- python -m mypkg.cli input.txt   # sampling, no code change
py-spy top --pid 12345                                          # live view of a running process
```

- `cProfile` adds overhead and distorts small functions; use it to rank candidates.
- `py-spy` samples from outside the process with little overhead, and works on running programs. It may need elevated permissions on some systems.
- Profile with coverage and debuggers turned off; they distort timings.

```python
import timeit

runs = timeit.repeat("f(data)", globals={"f": f, "data": data}, number=100, repeat=5)
print(f"best per call: {min(runs) / 100:.6f} s")
```

Use the minimum of repeats for micro-timings; it is the least noisy estimate.

## Algorithms and data structures

```python
# O(n * m): a list scan for every item
hits = [x for x in items if x in allowed_list]

# O(n + m): build a set once, then O(1) membership
allowed = set(allowed_list)
hits = [x for x in items if x in allowed]
```

- Membership tests on lists and tuples are linear; use `set` or `dict`.
- Build strings with `"".join(parts)`, not repeated `+=` in a loop.
- Sort once and use `bisect` for ranges, rather than filtering repeatedly.
- Use `collections.deque` for queues with pops from the left, not `list.pop(0)`.

## Caching

```python
from functools import lru_cache

@lru_cache(maxsize=4096)
def parse_rule(text: str) -> Rule:
    return compile_rule(text)
```

- Cache only pure functions with hashable arguments and a bounded size.
- Know the invalidation rule. A cache that outlives its inputs returns stale answers.
- Measure the hit rate with `cache_info()`. A low hit rate means the cache costs memory for nothing.

## Vectorisation with NumPy

```python
import numpy as np

values = np.asarray(samples, dtype=np.float64)
scaled = values * 2.0 + 1.0          # one pass in compiled code, no Python loop
mean = float(scaled.mean())
```

- Vectorised operations move the loop into compiled code. They help most on large arrays of numbers.
- Avoid converting back and forth between lists and arrays inside loops; convert once.
- Check the dtype. Mixed types silently produce slower or incorrect results.

## Processes for CPU-bound work

```python
from concurrent.futures import ProcessPoolExecutor

if __name__ == "__main__":
    with ProcessPoolExecutor() as pool:
        results = list(pool.map(score, batches, chunksize=32))
```

- Processes help when each item does enough work to outweigh startup and pickling.
- Large arguments are copied to each worker; pass file paths or ids and load inside the worker.
- Threads do not speed up pure Python CPU loops on the default CPython build.

## Local variables and hot loops

```python
append = out.append
for item in items:
    append(transform(item))
```

Binding a method to a local name saves attribute lookups in a tight loop. The gain is small; apply it only after the profiler points at that loop.

## Native code

Consider a native extension only after the algorithm, data structure and vectorisation options are exhausted. Options include Cython, Numba (for numeric loops), Rust with PyO3, or a C extension. Before writing one, check whether a maintained library already provides the operation (NumPy, Polars, orjson and similar). Each option adds a build toolchain, wheels per platform and maintenance.

## Memory

- Process large inputs with generators and chunked reads instead of building full lists.
- Use `__slots__` or `@dataclass(slots=True)` for millions of small objects.
- Measure with `tracemalloc` (standard library) to find the allocation sites.

## Checklist

- [ ] A benchmark command and realistic input exist before any change
- [ ] Baseline and result are recorded with the same method
- [ ] The change targets the top entry of the profile
- [ ] Caches are bounded and invalidation is understood
- [ ] A regression guard (benchmark or budget test) is added

## Common pitfalls

- Optimising without a profile, and changing code that is not on the hot path.
- Benchmarking with coverage, debug logging or a debugger attached.
- Comparing a single run; noise can exceed the gain. Repeat and compare minimums or medians.
- Eager f-strings in logging calls on hot paths. Use lazy `%s` arguments so formatting runs only when the level is enabled.
- Parallelising small tasks, so process startup and pickling cost more than the work.
- Assuming a newer Python version gives a specific speedup. Measure on your version.
