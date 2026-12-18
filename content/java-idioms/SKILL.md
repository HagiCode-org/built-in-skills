---
name: java-idioms
description: >
  Write and review modern idiomatic Java (17/21+): records, sealed interfaces, pattern matching, streams, Optional, immutability, and clean package boundaries. Use when writing Java services, domain models, or reviewing Java code for boilerplate or legacy patterns.
---

# Java idioms

## Purpose

Write modern Java that favors immutable data, explicit null handling, and small cohesive types over getter/setter boilerplate and deep inheritance.

## When to use

- Designing domain models, DTOs, or value types in Java 17/21+.
- Refactoring verbose POJOs, raw loops, or null-heavy code.
- Reviewing Java diffs for modern idioms and API clarity.

## Core principles

1. **Prefer records for immutable data carriers.** Replace boilerplate value classes with `record` and compact constructors for validation.
2. **Model closed hierarchies with `sealed` interfaces.** Pair `sealed` types with exhaustive `switch` pattern matching.
3. **Return `Optional` instead of `null` for absent results.** Never use `Optional` as a field type or method parameter.
4. **Keep streams readable.** Extract complex predicates/mappers to named methods; use a `for` loop when mutation or checked exceptions make a stream obscure.
5. **Program to interfaces at module boundaries.** Keep `List`, `Map`, and `Set` unmodifiable via `List.copyOf` / `Map.copyOf`.

## Workflow

1. Check `pom.xml` or `build.gradle*` for the target JDK version (17, 21, or 25) before using newer syntax.
2. Model data as `record`s and closed state machines as `sealed interface` hierarchies.
3. Validate invariants in compact constructors (`Objects.requireNonNull`, range checks).
4. Run `./mvnw test` or `./gradlew check` (including Checkstyle/SpotBugs/ErrorProne if configured).

## Snippets

```java
public sealed interface PaymentResult permits PaymentResult.Paid, PaymentResult.Declined {
    record Paid(String transactionId, long amountCents) implements PaymentResult {
        public Paid {
            Objects.requireNonNull(transactionId, "transactionId");
            if (amountCents <= 0) throw new IllegalArgumentException("amountCents must be positive");
        }
    }
    record Declined(String reason) implements PaymentResult {}
}

String describe(PaymentResult result) {
    return switch (result) {
        case PaymentResult.Paid p -> "Paid " + p.amountCents() + " (" + p.transactionId() + ")";
        case PaymentResult.Declined d -> "Declined: " + d.reason();
    };
}
```

## Checklist

- [ ] Value objects and DTOs use `record` where immutable.
- [ ] No public method returns `null` when `Optional` or an empty collection fits.
- [ ] Collections exposed from constructors or getters are unmodifiable.
- [ ] Formatter and static analyzers (`checkstyle`, `spotbugs`) pass.

## Common pitfalls

- **`Optional.get()` without checking**: use `orElseThrow`, `orElse`, or `map`.
- **Mutable static fields or `SimpleDateFormat`**: use `java.time` (`Instant`, `LocalDate`, `DateTimeFormatter`).
- **Swallowing exceptions in `catch (Exception e) {}`**: log with context or rethrow a domain exception.
