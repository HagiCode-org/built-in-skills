---
name: dotnet-idioms
description: >
  Modern C# and .NET idioms: nullable reference types, records, pattern matching, DI,
  options, logging, disposal, LINQ pitfalls and analyzer setup. Use when writing or
  reviewing C# code, or when the user asks for idiomatic or modern C#, nullable warnings,
  code style, editorconfig, analyzers, or record versus class.
---

# .NET idioms

## Purpose

Write C# that the compiler can check and that a reader can follow in one pass. Prefer the language and framework features the project already targets, and confirm them before use.

## When to use

- Writing new C# types, services or endpoints, or reviewing a diff.
- Fixing nullable warnings (CS86xx) or analyzer findings.
- Deciding between `class`, `record`, `struct` and `record struct`.
- Setting up `.editorconfig`, analyzers or code-style enforcement.

## Core principles

1. **Check the target before using a feature.** Read `<TargetFramework>` and `<LangVersion>` (or the SDK default for it) in the project file. Collection expressions, primary constructors and `required` members depend on the C# version.
2. **Make illegal states unrepresentable.** Use non-nullable types, records and `required` init properties instead of sentinel values and comments.
3. **Keep the compiler honest.** Enable nullable reference types and treat warnings as errors in CI for the projects you own.
4. **Inject, do not construct.** Pass dependencies through constructors and register them in DI with the right lifetime.
5. **Log structured data, not strings.** Message templates keep parameters queryable.

## Workflow

1. Read the project file and any `Directory.Build.props` for `Nullable`, `ImplicitUsings`, `TreatWarningsAsErrors` and `AnalysisLevel`.
2. Model data with `record` for immutable DTOs and value-like data; keep entities and services as `class`.
3. Validate arguments at public boundaries with `ArgumentNullException.ThrowIfNull` and `ArgumentOutOfRangeException.ThrowIfNegative` (available in .NET 8 and later; check your version).
4. Register services with explicit lifetimes and let the container validate them in development.
5. Run `dotnet build` with warnings visible, then fix the warnings rather than suppressing them.

```csharp
public sealed record OrderSummary(Guid OrderId, decimal Total, string? Note);

public static string Describe(object value) => value switch
{
    OrderSummary { Total: > 1000m } s => $"Large order {s.OrderId}",
    OrderSummary s => $"Order {s.OrderId}",
    null => "nothing",
    _ => value.ToString() ?? string.Empty,
};

public sealed class ReportService(ILogger<ReportService> logger, TimeProvider clock)
{
    public void Log(OrderSummary summary) =>
        logger.LogInformation("Order {OrderId} totalled {Total} at {Time}",
            summary.OrderId, summary.Total, clock.GetUtcNow());
}
```

## Options pattern

- Bind configuration once: `builder.Services.AddOptions<SmtpOptions>().Bind(config.GetSection("Smtp")).ValidateDataAnnotations().ValidateOnStart();`
- Inject `IOptions<T>` for fixed values, `IOptionsSnapshot<T>` for per-request values in scoped services, and `IOptionsMonitor<T>` for singletons that must see reloads.

## Disposal

- Use `using var` for synchronous and `await using` for `IAsyncDisposable`.
- Do not add finalizers to ordinary classes. Dispose the things you own; do not dispose what you were given unless the contract says so.

## LINQ pitfalls

- A deferred query re-runs on every enumeration. Materialize with `ToList()` or `ToArray()` when you enumerate more than once or when the source changes.
- Use `Any()` instead of `Count() > 0`.
- Avoid LINQ in hot loops where allocations matter; measure first.
- Capturing a loop variable in a lambda: copy it into a local inside the loop.

## Analyzers and style

- Add an `.editorconfig` at the repository root and set severities for rules the team cares about.
- Enable build-time enforcement with `<EnforceCodeStyleInBuild>true</EnforceCodeStyleInBuild>` and `<AnalysisLevel>` where your SDK supports it.
- Let a formatter (`dotnet format`) handle whitespace; do not debate it in review.

## Checklist

- [ ] Nullable annotations match the real contract; no blanket `!`.
- [ ] Public methods validate input and accept `CancellationToken` when they do I/O.
- [ ] Log calls use message templates, not interpolated strings.
- [ ] Every `IDisposable` or `IAsyncDisposable` you create is disposed.
- [ ] No service resolves a scoped dependency from a singleton.

## Common pitfalls

- `async void` outside event handlers: exceptions cannot be caught by the caller.
- `#pragma warning disable` without a reason comment hides real defects.
- `string` concatenation in log calls defeats structured logging and costs allocations on disabled levels.
- Using `record` for a mutable entity with identity: value equality makes two different rows compare equal.
- Relying on `default` for a non-nullable reference type: the compiler cannot warn about it.
- Copying a `struct` with mutable fields and mutating the copy.
