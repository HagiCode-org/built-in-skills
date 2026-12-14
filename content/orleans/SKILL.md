---
name: orleans
description: >
  Microsoft Orleans grain design: identity, single-threaded turns and reentrancy, persistence, timers
  and reminders, streams, placement, serialization and TestCluster tests. Use when designing or
  debugging grains or silos, or when the user mentions grain, silo, [Reentrant], IPersistentState,
  reminder, stream provider or TestCluster.
---

# Microsoft Orleans

## Purpose

Design Orleans applications around grains as units of state and concurrency. Orleans removes thread management from you, but it keeps its own rules: one turn at a time per grain, and every remote call crosses a serialization boundary.

## When to use

- Creating grain interfaces and implementations.
- Deciding whether state belongs in a grain, a stream or an external store.
- Adding persistence, timers, reminders or streams.
- Writing tests for grains or reviewing a grain for concurrency bugs.

## Core principles

1. **A grain is an identity plus state.** Choose keys that match business identity (an order id, a user id), and never a random id for data you need to find again.
2. **One turn at a time.** A grain handles one message at a time. Keep turns short and never block the thread.
3. **Send messages, not objects.** Callers hold grain references, never grain instances.
4. **Check the Orleans version.** Attribute names, timer APIs and storage configuration changed between major versions. Read the docs for your version before writing code.
5. **Design for failure.** Activations deactivate, silos restart and messages can be retried. Make writes idempotent.

## Grain design

```csharp
[GenerateSerializer]
public sealed record CartItem([property: Id(0)] string Sku, [property: Id(1)] int Quantity);

public interface ICartGrain : IGrainWithStringKey
{
    Task AddAsync(CartItem item);
    Task<IReadOnlyList<CartItem>> GetItemsAsync();
}

public sealed class CartGrain(
    [PersistentState("cart", "CartStore")] IPersistentState<CartState> state)
    : Grain, ICartGrain
{
    public async Task AddAsync(CartItem item)
    {
        state.State.Items.Add(item);
        await state.WriteStateAsync();
    }

    public Task<IReadOnlyList<CartItem>> GetItemsAsync() =>
        Task.FromResult<IReadOnlyList<CartItem>>(state.State.Items.ToArray());
}

[GenerateSerializer]
public sealed class CartState { [Id(0)] public List<CartItem> Items { get; set; } = []; }
```

- Keep grain interfaces small and return `Task` or `Task<T>`.
- Pass only serializable types. Mark them for the code generator and assign stable member ids.
- Do not expose `IPersistentState` or grain internals across the interface.

## Turns and reentrancy

- By default a grain is non-reentrant: while a turn awaits, the grain does not start another request. This makes state updates easy to reason about.
- `[Reentrant]` lets requests interleave at await points. Use it only when you re-check state after every `await`.
- Never call `Thread.Sleep`, `.Result` or `.Wait()` inside a grain. It blocks the scheduler for every request on that activation.
- Fan out with `Task.WhenAll` over grain calls, not sequential awaits in a loop, when the calls are independent.

## Persistence

- Read state through the state object after activation; write with `WriteStateAsync` after changing it.
- Writes are not atomic across grains. For a workflow that spans grains, use idempotent steps or a saga with compensations.
- Handle `InconsistentStateException` when another activation wrote first.

## Timers and reminders

- A grain timer runs only while the activation is alive and is lost on deactivation. Use it for work that can be recomputed.
- A reminder is durable and wakes a deactivated grain. Use it for work that must survive restarts. Its minimum period is set by the framework version; check the docs.
- Timer callbacks follow the same turn rules as other calls.

## Streams

- Use streams for event delivery between grains or to clients. Get a provider, then a stream by namespace and key.
- Subscribers receive events in order per stream, but delivery is at least once in common providers, so handlers must be idempotent.
- Implicit subscriptions (`[ImplicitStreamSubscription]`) activate grains for a namespace without explicit wiring.

## Placement and scaling

- Declare placement only when you need it: `[StatelessWorker]` for stateless compute with a bounded worker count, `[PreferLocalPlacement]` for locality with a client.
- Hot keys are a design problem: split the key space instead of tuning placement.

## Testing

```csharp
public sealed class ClusterFixture : IAsyncLifetime
{
    public TestCluster Cluster { get; } = new TestClusterBuilder().Build();

    public Task InitializeAsync() => Cluster.DeployAsync();
    public Task DisposeAsync() => Cluster.StopAllSilosAsync();
}

public sealed class CartTests(ClusterFixture fixture) : IClassFixture<ClusterFixture>
{
    [Fact]
    public async Task Added_item_is_returned()
    {
        var grain = fixture.Cluster.GrainFactory.GetGrain<ICartGrain>("cart-1");
        await grain.AddAsync(new CartItem("sku-1", 2));
        Assert.Single(await grain.GetItemsAsync());
    }
}
```

- Use `TestCluster` from the Orleans testing package. Configure storage providers in the cluster builder so tests use the same provider types as production, or in-memory fakes where the test is about grain logic only.
- Test reentrancy and interleaving explicitly when a grain uses `[Reentrant]`.

## Checklist

- [ ] Grain keys match business identity.
- [ ] No blocking calls and no `Task.Run` that escapes the turn.
- [ ] Every serialized type has a generated serializer and stable member ids.
- [ ] Writes are idempotent where a retry can happen.
- [ ] Multi-grain workflows define what happens after a partial failure.

## Common pitfalls

- Treating a grain reference as a live object and caching its results across turns without a version or expiry.
- Storing large blobs in grain state: every activation loads them.
- Using a grain per request for data that could be one grain per entity: the activation count explodes.
- Assuming a grain call is a local method call: arguments are copied and exceptions cross the boundary.
- Forgetting that a deactivated grain loses its timers and in-memory fields.
- Using static mutable fields for cache or counters: they are shared across grains and silos.
