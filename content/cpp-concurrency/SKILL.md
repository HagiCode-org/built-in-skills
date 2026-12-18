---
name: cpp-concurrency
description: >
  Write race-free concurrent C++: std::jthread, std::scoped_lock, std::condition_variable, std::atomic memory orders, and avoiding data races and deadlocks. Use when writing multithreaded C++ or debugging TSan findings.
---

# C++ concurrency

## Purpose

Make C++ threads join safely on every path and guard shared state without deadlocks or data races.

## When to use

- Spawning worker threads or thread pools in C++.
- Synchronizing shared state with mutexes, atomics, or condition variables.
- Debugging ThreadSanitizer (TSan) race reports or deadlocks.

## Core principles

1. **Prefer `std::jthread` (C++20) over `std::thread`.** It joins automatically on destruction and supports `std::stop_token`.
2. **Lock multiple mutexes with `std::scoped_lock(m1, m2)`.** Avoid manual `lock()`/`unlock()` and inconsistent lock order.
3. **Always use a predicate with `condition_variable::wait`.** Spurious wakeups happen.
4. **Default to `std::memory_order_seq_cst` for atomics** unless profiling proves relaxed/acquire-release is needed and formally justified.

## Workflow

1. Prefer message passing or thread-local work over shared mutable state.
2. Protect invariants with `std::mutex` + `std::scoped_lock` / `std::unique_lock`.
3. Verify with `-fsanitize=thread` under stress.

## Snippets

```cpp
std::mutex mtx;
std::condition_variable cv;
std::queue<Task> queue;
bool stopping = false;

void worker(std::stop_token st) {
    while (true) {
        std::unique_lock lock(mtx);
        cv.wait(lock, [&] { return !queue.empty() || stopping || st.stop_requested(); });
        if (queue.empty()) return;
        auto task = std::move(queue.front());
        queue.pop();
        lock.unlock();
        task();
    }
}
```

## Checklist

- [ ] Every `std::thread` is joined or detached before destruction (or uses `std::jthread`).
- [ ] Every `cv.wait` has a predicate.
- [ ] TSan run is clean.

## Common pitfalls

- **Holding a mutex across callbacks or blocking I/O**: causes deadlocks and contention.
- **Using `volatile` for thread synchronization**: `volatile` is for MMIO, not atomics.
