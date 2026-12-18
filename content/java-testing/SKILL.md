---
name: java-testing
description: >
  Write fast, reliable Java tests with JUnit 5, AssertJ, Mockito, and Testcontainers: parameterized tests, test slices, deterministic clocks, and avoiding brittle mocks. Use when writing or fixing Java unit or integration tests.
---

# Java testing

## Purpose

Structure Java tests so business logic runs in milliseconds with JUnit 5 and real DB/broker integrations are verified cleanly with Testcontainers.

## When to use

- Writing unit tests with JUnit 5 (`@Test`, `@ParameterizedTest`) and AssertJ.
- Testing Spring Boot slices (`@WebMvcTest`, `@DataJpaTest`) or Testcontainers.
- Fixing flaky or slow Java test suites.

## Core principles

1. **Use AssertJ for expressive assertions.** Prefer `assertThat(actual).isEqualTo(expected)` over raw `assertEquals`.
2. **Use `@ParameterizedTest` with `@MethodSource` or `@CsvSource`** instead of copy-pasted test methods.
3. **Inject `Clock` for time-dependent logic.** Use `Clock.fixed(...)` in tests.
4. **Mock boundaries, not value objects.** Prefer real instances or in-memory fakes for domain types.
5. **Share Testcontainers across the test class or suite** (`@ServiceConnection` in Spring Boot 3.1+).

## Workflow

1. Write pure unit tests for domain rules without Spring context.
2. Use `@WebMvcTest` for HTTP serialization/validation and `@DataJpaTest` for queries.
3. Use Testcontainers for PostgreSQL/Kafka/Redis integration tests.
4. Run `./mvnw test` (unit) and `./mvnw verify` (integration) to confirm isolation.

## Snippets

```java
@ParameterizedTest
@CsvSource({"100, 10, 90", "50, 0, 50"})
void appliesDiscount(int price, int discount, int expected) {
    var calc = new PriceCalculator(Clock.fixed(Instant.parse("2026-01-01T00:00:00Z"), ZoneOffset.UTC));
    assertThat(calc.apply(price, discount)).isEqualTo(expected);
}
```

## Checklist

- [ ] Tests do not depend on wall-clock time, random seeds, or execution order.
- [ ] No `Thread.sleep` in async tests (use Awaitility).
- [ ] Integration tests clean up or isolate state per test.

## Common pitfalls

- **Booting `@SpringBootTest` for every unit test**: slows the suite to a crawl.
- **Over-specifying Mockito `verify()` calls**: couples tests to implementation details.
