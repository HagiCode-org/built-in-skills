---
name: rust-async-tokio
description: >
  Async Rust with tokio: spawning and JoinSet, select! and cancellation safety, channels,
  spawn_blocking, timeouts, graceful shutdown and pitfalls such as locks held across await. Use when
  writing or debugging async Rust services, or when the user mentions tokio, select!, spawn, Send
  errors, mpsc or shutdown.
---

# Async Rust with tokio

## Purpose

Run concurrent I/O in Rust without losing work, leaking tasks or blocking the runtime. Async code is cooperative: a task keeps the thread until it reaches an `.await`, so any long synchronous step stalls every other task on that thread.

## When to use

- Writing a network service, a worker, a CLI that does concurrent I/O, or a client library.
- Debugging a hang, a task that never ends, or a `future is not Send` compile error.
- Designing shutdown, timeouts or message passing between tasks.

## Core principles

1. **Never block the runtime.** No `std::thread::sleep`, blocking file or network calls, or long CPU loops inside async code. Use `tokio::time::sleep`, async I/O, or `spawn_blocking`.
2. **Every spawned task has an owner.** Keep its `JoinHandle` or put it in a `JoinSet` so you can await, cancel and observe its result.
3. **Cancellation is dropping the future.** Any `.await` point can be the last one. Write state changes so a drop at any `.await` leaves consistent data.
4. **Do not hold a lock across `.await` unless it is a tokio lock.** A `std::sync::MutexGuard` is not `Send` and blocks the thread.
5. **Shut down on purpose.** Signal, stop accepting work, drain, then exit with a deadline.

## Runtime and spawning

```rust
#[tokio::main]
async fn main() -> anyhow::Result<()> {
    let mut tasks = tokio::task::JoinSet::new();
    for id in 0..4 {
        tasks.spawn(worker(id));
    }
    while let Some(result) = tasks.join_next().await {
        result??;               // outer: JoinError (panic/cancel), inner: worker error
    }
    Ok(())
}

async fn worker(id: u32) -> anyhow::Result<()> {
    tokio::time::sleep(std::time::Duration::from_millis(10)).await;
    println!("worker {id} done");
    Ok(())
}
```

- `tokio::spawn` requires `'static` and `Send` futures. Move owned data in, or wrap shared state in `Arc`.
- Check the runtime flavour and features your `tokio` dependency enables (`rt-multi-thread`, `macros`, `time`, `net`) before assuming they exist.

## select! and cancellation safety

```rust
loop {
    tokio::select! {
        biased;
        _ = shutdown.cancelled() => break,
        Some(job) = rx.recv() => handle(job).await,
    }
}
```

- The branch that does not win is dropped. Only use futures in `select!` that are cancellation safe.
- `mpsc::Receiver::recv` is cancellation safe: no message is lost if the future is dropped. `AsyncReadExt::read_exact` is not: partial data is lost.
- Check the tokio documentation of each method for a "cancellation safety" section before using it in `select!`.

## Channels

| Channel | Use for |
| --- | --- |
| `mpsc` | Many producers, one consumer; work queues with bounded capacity. |
| `oneshot` | A single reply to a single request. |
| `watch` | Latest value for many readers (config, status). |
| `broadcast` | Every subscriber gets every message; slow receivers lag. |

- Prefer bounded `mpsc::channel(n)` for backpressure. The `send` future waits when full.
- When every sender is dropped, `recv` returns `None`. Use that as the stop signal.

## Blocking work

- CPU-heavy or blocking calls go through `tokio::task::spawn_blocking(move || ...)`. Await the handle.
- Do not call `Runtime::block_on` or `Handle::block_on` from inside async code; it panics.
- Use `tokio::fs` for simple file operations, or `spawn_blocking` around `std::fs` for many small ones.

## Timeouts and shutdown

```rust
let result = tokio::time::timeout(Duration::from_secs(5), fetch(url)).await;
```

- `timeout` drops the inner future when it expires. Cancellation safety applies.
- For graceful shutdown, use `tokio_util::sync::CancellationToken` shared by tasks. Listen for `ctrl_c` with `tokio::signal::ctrl_c()`, cancel the token, then await the `JoinSet` under a deadline.
- After the deadline, abort remaining tasks with `JoinSet::abort_all` and log what was abandoned.

## Synchronization

- Use `std::sync::Mutex` for short critical sections that never await. This is faster and avoids the `Send` trap.
- Use `tokio::sync::Mutex` only when the guard must be held across an `.await`. Prefer restructuring first.
- `tokio::sync::Semaphore` limits concurrency across tasks.

## Checklist

- [ ] No blocking call is reachable from an async function without `spawn_blocking`.
- [ ] Every spawned task is joined, aborted or intentionally detached with a comment.
- [ ] Each `select!` branch is cancellation safe.
- [ ] Channels are bounded and the stop condition is defined.
- [ ] Shutdown has a deadline and a log line for abandoned work.

## Common pitfalls

- Holding a `std::sync::MutexGuard` across `.await`: compile error `future is not Send`, or a deadlock when the lock is re-entered.
- `tokio::spawn` inside a loop with no limit: memory grows with input.
- Ignoring the `JoinHandle` result: a panicking task disappears silently.
- Using `thread::sleep` in a test to wait for a task: use `tokio::time::pause` and `advance` in tests, or signals.
- Calling `.await` inside `Drop`: `Drop` is synchronous; spawn cleanup or use an explicit close method.
- Assuming `select!` runs all ready branches: it picks one at random unless `biased` is set.
- Forgetting that `tokio::main` builds a multi-thread runtime by default in common setups; shared state needs `Send` and `Sync`.
