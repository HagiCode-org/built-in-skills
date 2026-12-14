---
name: dotnet-testing
description: >
  Testing .NET code with xUnit or NUnit: unit tests, fakes versus mocks, test data builders,
  Testcontainers integration tests, snapshots, deterministic time, flaky-test fixes and coverage. Use
  when adding or fixing .NET tests, or when the user mentions xUnit, NUnit, Moq, NSubstitute,
  Testcontainers, Verify, flaky tests or coverlet.
---

# .NET testing

## Purpose

Write tests that fail for the right reason, pass reliably, and run fast enough to stay on in every change. Test behaviour through public surfaces; use real infrastructure where the behaviour depends on it.

## When to use

- Adding tests for a feature, bug fix or refactoring.
- Reviewing a test project for brittleness, slowness or duplication.
- Setting up integration tests that need a database, queue or HTTP host.
- Diagnosing intermittent failures.

## Core principles

1. **Test behaviour, not implementation.** A test that breaks on a private refactor is a cost, not a safety net.
2. **Prefer fakes you own over mocks of types you do not own.** Mock interfaces at system boundaries; use real objects for value types and simple collaborators.
3. **Real dependencies for real behaviour.** SQL, serialization and HTTP pipelines are tested against the real thing, through containers or a test host.
4. **Deterministic by construction.** No wall clock, no random seed without a fixed value, no shared mutable state between tests.
5. **Fast by default.** Unit tests in milliseconds; integration tests in a separate project or category so they can be run on their own.

## Framework choice

- xUnit: constructor for per-test setup, `IAsyncLifetime` for async setup and teardown, `IClassFixture<T>` and `ICollectionFixture<T>` for shared expensive resources.
- NUnit: `[SetUp]` and `[TearDown]` for each test, `[OneTimeSetUp]` for shared fixtures, `[TestCase]` for data.
- Use the framework the solution already uses. Do not mix two in one project.

```csharp
public sealed class PriceCalculatorTests
{
    [Theory]
    [InlineData(0, 0)]
    [InlineData(100, 10)]
    [InlineData(999, 99)]
    public void Discount_is_ten_percent(decimal price, decimal expected)
    {
        var calculator = new PriceCalculator(new FixedRates(0.10m));
        Assert.Equal(expected, calculator.Discount(price));
    }
}
```

## Test data builders

```csharp
public sealed class OrderBuilder
{
    private Guid _id = Guid.NewGuid();
    private decimal _total = 10m;

    public OrderBuilder WithTotal(decimal total) { _total = total; return this; }
    public Order Build() => new(_id, _total);
}
```

- Give the builder working defaults so each test sets only what matters to it.
- Keep builders in the test project; do not let them leak into production code.

## Mocks and fakes

- A fake is a small working implementation (for example an in-memory repository). It is easier to read and survives refactoring.
- Mocking libraries such as NSubstitute or Moq are fine for boundary interfaces. Assert on outcomes first; assert on call counts only when the call is the behaviour.
- Check the licence and maintenance status of any mocking library before you adopt it.

## Integration tests

- Use Testcontainers for .NET to start a real database or broker per test run, and share it through a collection fixture.
- Reset state between tests with transactions, a respawn-style cleaner or a fresh schema per test class.
- Keep integration tests in their own project or trait so unit runs stay quick.
- For HTTP, use `WebApplicationFactory<TProgram>` (see the aspnet-core skill).

## Snapshot tests

- Verify-style libraries (for example `Verify.Xunit`) compare a serialized result with an approved file.
- Review every changed approved file in the diff. A snapshot update accepted without reading is an untested change.
- Scrub unstable values (ids, timestamps) before comparison.

## Deterministic time and randomness

- Inject `TimeProvider` (.NET 8 and later) and use `FakeTimeProvider` from `Microsoft.Extensions.TimeProvider.Testing` to control the clock.
- Use a fixed seed for `Random` in tests, and name it in the test.
- Replace `Task.Delay` waits with signals: a `TaskCompletionSource`, a channel, or a polling helper with a deadline.

## Flaky tests

1. Reproduce with the test run in a loop (`dotnet test --filter` repeated in a script) to measure the rate.
2. Look for shared static state, parallel tests writing the same file or table, and time-dependent asserts.
3. Fix the cause. Quarantine only with an owner and a deadline, and mark the test so it is visible in reports.

## Running and coverage

```bash
dotnet test --filter "FullyQualifiedName~Orders"
dotnet test --collect:"XPlat Code Coverage"
```

- Coverage is a signal for untested code, not a quality target. Read the uncovered branches of the important logic instead of chasing a percentage.
- Coverage collection needs the coverlet collector package in the test project. Use ReportGenerator to turn the output into a readable report.

## Checklist

- [ ] Each test has one clear reason to fail and a name that states the behaviour.
- [ ] No test depends on another test's order or side effects.
- [ ] No `Thread.Sleep` or real wall-clock wait.
- [ ] Integration tests use the same provider type as production.
- [ ] Snapshot diffs were reviewed, not auto-accepted.

## Common pitfalls

- Asserting on the mock's internal calls instead of the result.
- Sharing one database or one static cache across parallel test classes.
- Using `DateTime.Now` inside the code under test: the test cannot control it.
- Catching exceptions in a test and asserting nothing: the test passes whatever happens. Use `Assert.Throws` or `Assert.ThrowsAsync`.
- Huge `[MemberData]` sets that hide which case failed; prefer named cases.
- Treating a green run in one environment as proof when the test depends on the machine's locale, time zone or file system case sensitivity.
