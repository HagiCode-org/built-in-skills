---
name: java-spring-patterns
description: >
  Build maintainable Spring Boot services: constructor injection, REST controllers, Bean Validation, @Transactional boundaries, configuration properties, and ProblemDetail errors. Use when working on Spring Boot APIs, services, or JPA repositories.
---

# Java Spring Boot patterns

## Purpose

Keep Spring Boot applications modular, testable without starting the full container, and predictable at transaction and HTTP boundaries.

## When to use

- Adding or reviewing `@RestController`, `@Service`, or Spring Data JPA code.
- Configuring `@ConfigurationProperties` or `@Transactional` boundaries.
- Standardizing error responses with `@RestControllerAdvice` and `ProblemDetail`.

## Core principles

1. **Constructor injection only.** Omit `@Autowired` on single-constructor classes; keep fields `private final`.
2. **Keep `@Transactional` at the service boundary, not on controllers or repositories.** Use `@Transactional(readOnly = true)` for queries.
3. **Never expose JPA entities directly in REST responses.** Map to immutable `record` DTOs to prevent lazy-loading and over-posting bugs.
4. **Bind typed config with `@ConfigurationProperties` + `@Validated`.** Avoid scattered `@Value` strings.
5. **Return RFC 9457 `ProblemDetail` from `@RestControllerAdvice`.** Keep error contracts uniform across endpoints.

## Workflow

1. Define request/response `record`s with Jakarta Validation annotations (`@NotBlank`, `@Positive`).
2. Keep controllers thin: validate input, call one service method, return HTTP status + DTO.
3. Place `@Transactional` on the service method that owns the unit of work; avoid external HTTP calls inside transactions.
4. Test controllers with `@WebMvcTest` and repositories with `@DataJpaTest`.

## Snippets

```java
@ConfigurationProperties(prefix = "app.billing")
@Validated
public record BillingProperties(@NotBlank String currency, @Positive int timeoutSeconds) {}

@RestController
@RequestMapping("/api/orders")
public class OrderController {
    private final OrderService orders;
    public OrderController(OrderService orders) { this.orders = orders; }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public OrderDto create(@Valid @RequestBody CreateOrderRequest req) {
        return orders.create(req);
    }
}
```

## Checklist

- [ ] No field injection (`@Autowired` on fields).
- [ ] No JPA entity returned from `@RestController`.
- [ ] Long-running HTTP/RPC calls are outside `@Transactional`.
- [ ] N+1 queries checked with `JOIN FETCH` or `@EntityGraph`.

## Common pitfalls

- **Self-invocation of `@Transactional` methods**: Spring proxy is bypassed when calling `this.method()`.
- **`spring.jpa.open-in-view=true` hiding N+1 queries**: disable OSIV and fetch needed associations explicitly.
- **Catching `Exception` inside `@Transactional` without `rollbackFor`**: checked exceptions do not roll back by default.
