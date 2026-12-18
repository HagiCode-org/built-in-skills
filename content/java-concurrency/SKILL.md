---
name: java-concurrency
description: >
  Write safe concurrent Java: virtual threads (Java 21+), structured concurrency, ExecutorService lifecycle, CompletableFuture composition, and thread-safe state. Use when handling async I/O, parallel tasks, thread pools, or race conditions in Java.
---

# Java concurrency

## Purpose

Choose the right concurrency primitive on the JVM and avoid thread leaks, deadlocks, and carrier-thread pinning.

## When to use

- Using Java 21+ virtual threads (`Executors.newVirtualThreadPerTaskExecutor()`).
- Composing async calls with `CompletableFuture` or `ExecutorService`.
- Diagnosing race conditions, thread starvation, or `synchronized` pinning.

## Core principles

1. **Use virtual threads for blocking I/O, platform pools for CPU work.** Never pool virtual threads; create one per task.
2. **Avoid `synchronized` around blocking I/O on virtual threads.** Prefer `ReentrantLock` in Java 21-23 to avoid pinning carrier threads.
3. **Always bound and shut down executors.** Use try-with-resources on `ExecutorService` (Java 19+) or explicit `shutdown()`/`awaitTermination()`.
4. **Isolate mutable state.** Prefer immutable messages, `ConcurrentHashMap`, or `Atomic*` over coarse locks.
5. **Propagate cancellation and deadlines.** Check `Thread.currentThread().isInterrupted()` and restore interrupt status on `InterruptedException`.

## Workflow

1. Classify the workload: blocking I/O (virtual threads) vs CPU-bound (`ForkJoinPool` / fixed pool sized to cores).
2. Replace ad-hoc `new Thread(...)` with managed `ExecutorService` or `StructuredTaskScope`.
3. Audit shared collections and locks for contention and lock ordering.
4. Verify timeout and interruption handling under load tests.

## Snippets

```java
try (var executor = Executors.newVirtualThreadPerTaskExecutor()) {
    Future<User> userFuture = executor.submit(() -> fetchUser(userId));
    Future<Orders> ordersFuture = executor.submit(() -> fetchOrders(userId));
    return new Profile(userFuture.get(2, TimeUnit.SECONDS), ordersFuture.get(2, TimeUnit.SECONDS));
}
```

## Checklist

- [ ] Every `ExecutorService` is closed or managed by the container.
- [ ] `InterruptedException` restores the interrupt flag (`Thread.currentThread().interrupt()`).
- [ ] No `CompletableFuture.join()` without timeouts on external calls.
- [ ] Shared mutable state is guarded consistently or replaced by concurrent collections.

## Common pitfalls

- **Using `ForkJoinPool.commonPool()` for blocking HTTP/DB calls**: starves parallel streams and CompletableFutures.
- **Forgetting `exceptionally` / `handle` on `CompletableFuture`**: silently drops async errors.
- **`HashMap` read/written concurrently**: causes infinite loops or lost updates; use `ConcurrentHashMap`.
