---
name: kotlin-backend-ktor-spring
description: >
  Build Kotlin backend services with Ktor or Spring Boot: kotlinx.serialization, routing, validation, status pages, and database access. Use when building HTTP APIs or microservices in Kotlin.
---

# Kotlin backend with Ktor and Spring

## Purpose

Combine Kotlin's type safety and coroutines cleanly with Ktor or Spring Boot WebFlux/MVC.

## When to use

- Designing Ktor routes/plugins or Spring Boot Kotlin controllers/services.
- Configuring `kotlinx.serialization` or Jackson Kotlin module.

## Core principles

1. **Use `@Serializable` DTOs** with explicit field names and validation.
2. **In Spring Boot, apply `kotlin("plugin.spring")`** so `@Service`/`@Transactional` classes are open for proxying.
3. **In Ktor, install `StatusPages` and `ContentNegotiation`** centrally and keep route handlers thin.

## Workflow

1. Define `@Serializable` request/response models.
2. Validate inputs at the route/controller boundary.
3. Test routes with Ktor `testApplication` or Spring `MockMvc`/`WebTestClient`.

## Snippets

```kotlin
@Serializable
data class CreateItemRequest(val name: String, val quantity: Int)

fun Route.itemRoutes(service: ItemService) {
    post("/items") {
        val req = call.receive<CreateItemRequest>()
        call.respond(HttpStatusCode.Created, service.create(req))
    }
}
```

## Checklist

- [ ] `plugin.spring` / `plugin.jpa` enabled when using Spring/JPA with Kotlin.
- [ ] Centralized error handling maps domain exceptions to HTTP status codes.

## Common pitfalls

- **Final classes in Spring/JPA** without the `allopen` / `kotlin-spring` compiler plugin.
