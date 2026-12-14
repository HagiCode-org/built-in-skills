---
name: dotnet-async-concurrency
description: >
  Async and concurrent .NET code: Task and ValueTask rules, CancellationToken propagation, sync-over-
  async deadlocks, channels, locks, bounded parallelism and IAsyncEnumerable. Use when writing or
  debugging async C# code, hangs, cancellation or throughput problems, or when the user mentions async
  void, ConfigureAwait, Channel, SemaphoreSlim or ForEachAsync.
---

# .NET async and concurrency

## Purpose

Write asynchronous code that completes, cancels and reports errors predictably. Most production hangs and lost exceptions come from a few patterns: blocking on async work, unbounded fan-out, and fire-and-forget tasks.

## When to use

- Adding `async` methods or background work.
- Investigating a hang, a thread-pool starvation or a deadlock.
- Choosing between `Task`, `ValueTask`, channels, locks and dataflow.
- Reviewing code that passes cancellation tokens or runs work in parallel.

## Core principles

1. **Async all the way.** Once a call path is async, keep it async. Blocking with `.Result`, `.Wait()` or `GetAwaiter().GetResult()` is a defect in server code.
2. **Every awaitable operation takes a cancellation token** when it can wait long or do I/O.
3. **Bound concurrency explicitly.** Unbounded `Task.WhenAll` over a large input is a self-inflicted load spike.
4. **Every task is awaited or observed.** Fire-and-forget loses exceptions.
5. **Locks protect memory, not I/O.** Never hold a lock across an `await` with `lock`.

## Task and ValueTask

- Return `Task` or `Task<T>` by default. Return `ValueTask<T>` only on hot paths that often complete synchronously (for example a cache hit). Never await a `ValueTask` twice or store it; convert with `.AsTask()` when you need that.
- `async void` is only for event handlers. Other `async void` methods cannot be awaited and their exceptions crash the process.
- Use `ConfigureAwait(false)` in library code that does not need the caller's context. ASP.NET Core application code has no synchronization context, so it is rarely needed there.

```csharp
public async Task<Report> BuildAsync(Guid id, CancellationToken ct)
{
    var rows = await repository.LoadAsync(id, ct).ConfigureAwait(false);
    ct.ThrowIfCancellationRequested();
    return Report.From(rows);
}

// Await a task that does not accept a token, but still stop waiting on cancel.
await legacyTask.WaitAsync(ct);
```

## Cancellation

- Pass the token down. Do not drop it at the first layer.
- Link tokens with `CancellationTokenSource.CreateLinkedTokenSource(ct, timeoutCts.Token)` for combined timeouts.
- Catch `OperationCanceledException` only where you can act on it; let it propagate otherwise.
- `WaitAsync(ct)` stops the wait but does not cancel the underlying work. Cancel the work itself when you can.

## Bounded parallelism

```csharp
await Parallel.ForEachAsync(
    items,
    new ParallelOptions { MaxDegreeOfParallelism = 8, CancellationToken = ct },
    async (item, token) => await ProcessAsync(item, token));
```

- Use `Parallel.ForEachAsync` for I/O-bound work with a fixed limit.
- Use `Parallel.For` or `Parallel.ForEach` only for CPU-bound work.
- A `SemaphoreSlim` with `WaitAsync` gives a limit when the work is not a simple loop.

## Channels

```csharp
var channel = Channel.CreateBounded<Job>(new BoundedChannelOptions(100)
{
    FullMode = BoundedChannelFullMode.Wait,
    SingleReader = true,
});

// Producer
await channel.Writer.WriteAsync(job, ct);
channel.Writer.Complete();

// Consumer
await foreach (var job in channel.Reader.ReadAllAsync(ct))
    await HandleAsync(job, ct);
```

- Bounded channels give backpressure. Unbounded channels hide memory growth.
- Call `Complete()` (or `Complete(ex)`) when the producer finishes, or readers wait forever.

## Locks

- Use `lock` only for short, synchronous critical sections with no `await` inside.
- For async critical sections use `SemaphoreSlim(1, 1)` with `WaitAsync` and release in `finally`.
- Use `Interlocked` for single counters and flags.
- `ConcurrentDictionary.GetOrAdd` may run the value factory more than once. Use `Lazy<T>` or `GetOrAdd` with a lazy value when the factory is expensive or has side effects.

## Dataflow and async enumeration

- TPL Dataflow (`ActionBlock<T>` with `BoundedCapacity` and `MaxDegreeOfParallelism`) fits pipelines with several stages. Link blocks with `PropagateCompletion = true`.
- Write async iterators with `yield return` inside an `async IAsyncEnumerable<T>` method. Accept a token with `[EnumeratorCancellation]` and call `WithCancellation(ct)` on the consumer.

## Checklist

- [ ] No `.Result`, `.Wait()` or `GetAwaiter().GetResult()` on a server path.
- [ ] Every fan-out has a concurrency limit.
- [ ] Every background task has an owner that awaits it or logs its exception.
- [ ] Locks never span an `await`.
- [ ] Channels are bounded and completed by their producer.

## Common pitfalls

- Sync-over-async deadlock: a blocking call on the UI or legacy ASP.NET thread waits for a continuation that needs that same thread.
- `Task.Run` around already-async I/O: it wastes a thread-pool thread and hides the real cost.
- `Task.WhenAll` over thousands of items with no limit: the downstream service is overloaded.
- A `catch` that swallows `OperationCanceledException` and keeps working after the caller gave up.
- Using `Task.Delay` in tests to wait for work: the test becomes timing-dependent.
- Reusing one `CancellationTokenSource` after `Cancel()`: once cancelled it stays cancelled.
- A `ValueTask` stored in a field and awaited later: its result may not be reusable.
