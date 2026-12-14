---
name: py-concurrency
description: >
  Choose and use Python concurrency: threads, processes and asyncio, with the GIL's effect on CPU work, asyncio TaskGroup and
  timeouts, cancellation, blocking calls, concurrent.futures, and common pitfalls. Use when a Python program is slow on I/O or CPU,
  when adding async code, when deciding between threads, processes and asyncio, or when a task hangs or is never cancelled.
  Triggers: asyncio, TaskGroup, to_thread, ThreadPoolExecutor, ProcessPoolExecutor, GIL, CancelledError, deadlock, race condition.
---

# Python Concurrency

Pick the model that matches the bottleneck, then keep the code's shared state, cancellation and blocking calls under control.

## When to use

- A program waits on network or disk and should overlap that waiting.
- A pure Python computation is too slow on one core.
- Adding `async def` code to a service, or mixing async code with blocking libraries.
- A task hangs, leaks, is never cancelled, or races on shared data.

## Core principles

- Match the model to the bottleneck. I/O waiting: threads or asyncio. CPU work in pure Python: processes, or a native library that releases the GIL.
- The GIL lets one thread run Python bytecode at a time in the default CPython build. Threads still help while a thread waits on I/O or inside C code that releases the GIL.
- Free-threaded CPython builds (opt-in in recent versions) change this. Check which interpreter you run and its release notes before assuming either behaviour.
- Structured concurrency beats loose tasks: every task has an owner that waits for it and handles its failure.

## Choosing a model

| Bottleneck | Start with |
| --- | --- |
| Many network calls, async-capable client | `asyncio` with `TaskGroup` |
| Blocking library (no async API) | `ThreadPoolExecutor`, or `asyncio.to_thread` |
| Pure Python CPU work | `ProcessPoolExecutor` |
| Heavy numeric work | vectorised NumPy or native code, then processes if needed |

## asyncio with TaskGroup

```python
import asyncio
import httpx

async def fetch(client: httpx.AsyncClient, url: str) -> bytes:
    async with asyncio.timeout(5):           # 3.11+
        resp = await client.get(url)
        resp.raise_for_status()
        return resp.content

async def fetch_all(urls: list[str]) -> list[bytes]:
    async with httpx.AsyncClient() as client, asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(fetch(client, u)) for u in urls]
    return [t.result() for t in tasks]

if __name__ == "__main__":
    asyncio.run(fetch_all(["https://example.com"]))
```

- `TaskGroup` (3.11+) waits for all tasks and cancels the rest when one fails. Prefer it to bare `gather` with fire-and-forget tasks.
- `asyncio.timeout` (3.11+) cancels a block on deadline.
- Keep references to tasks you create. The event loop holds only weak references, so an unreferenced task can be garbage collected mid-run.

## Blocking calls in async code

```python
async def handle(path: str) -> dict:
    data = await asyncio.to_thread(parse_large_file, path)  # runs in a worker thread
    return data
```

- A blocking call inside a coroutine (`time.sleep`, `requests.get`, a big JSON parse) stalls every other task. Use `await asyncio.sleep` and an async client, or `to_thread`.
- Limit concurrency with `asyncio.Semaphore(n)` so you do not open thousands of connections.

## Cancellation

```python
async def worker(queue: asyncio.Queue[str]) -> None:
    while True:
        item = await queue.get()
        try:
            await process(item)
        except asyncio.CancelledError:
            await save_progress()   # cleanup is allowed
            raise                   # then always re-raise
        finally:
            queue.task_done()
```

- Never swallow `CancelledError`. Catching it and continuing breaks shutdown and timeouts.
- Cleanup belongs in `finally` or an async context manager, and must not await forever; bound it with a timeout.

## Threads and processes

```python
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

def download(url: str) -> int:
    ...

def crunch(chunk: list[int]) -> int:
    return sum(x * x for x in chunk)

with ThreadPoolExecutor(max_workers=8) as pool:
    sizes = list(pool.map(download, urls))

if __name__ == "__main__":
    with ProcessPoolExecutor() as pool:
        totals = list(pool.map(crunch, chunks, chunksize=64))
```

- Processes need the `if __name__ == "__main__":` guard, and arguments and results must be picklable.
- The default process start method depends on the platform and Python version; check the `multiprocessing` docs for your version.
- Each process pays startup and pickling costs. Batch work so each item is large enough to be worth it.

## Shared state

- Shared mutable data between threads needs a `threading.Lock`, or a `queue.Queue`, which is already thread-safe.
- Prefer passing values through queues or return values over sharing objects.
- In asyncio, a single thread runs the coroutines, so you rarely need locks, but `await` points still allow interleaving; protect read-modify-write sequences with `asyncio.Lock` when they span an await.

## Checklist

- [ ] The model matches the bottleneck, and the choice is written down
- [ ] Every created task is awaited, cancelled or stored
- [ ] No blocking call runs directly inside a coroutine
- [ ] `CancelledError` is re-raised after cleanup
- [ ] Concurrency is bounded with a semaphore, pool size or queue size
- [ ] Process entry points have the `__main__` guard

## Common pitfalls

- Expecting threads to speed up pure Python CPU loops on the default build. Measure first.
- Calling `asyncio.run` from inside a running loop, which raises. Nest through `await` instead.
- `asyncio.gather` without cancellation handling: one failure leaves sibling tasks running. `TaskGroup` cancels them.
- Unbounded queues or unbounded `gather` over large inputs, which exhaust memory or sockets.
- Deadlocks from waiting on a future whose worker is blocked waiting on you.
- Race conditions from check-then-act on shared dictionaries across threads.
- Blocking the loop with `time.sleep` in a test or a helper, so timing looks random.
