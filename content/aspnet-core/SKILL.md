---
name: aspnet-core
description: >
  ASP.NET Core design: minimal APIs versus controllers, middleware order, validation, ProblemDetails,
  authentication, configuration, health checks, OpenAPI, versioning and WebApplicationFactory tests.
  Use when building or reviewing an ASP.NET Core API, or when the user mentions middleware order,
  ProblemDetails, Program.cs, JWT bearer or health endpoints.
---

# ASP.NET Core

## Purpose

Build HTTP services whose request pipeline, error shape, security and tests are explicit. Most defects in ASP.NET Core apps come from the order of middleware, unvalidated input, or error responses that leak internals.

## When to use

- Creating or changing `Program.cs`, endpoints, filters or middleware.
- Choosing between minimal APIs and controllers.
- Designing error responses, authentication or API versions.
- Writing tests for HTTP behaviour.

## Core principles

1. **Check the framework version first.** Templates, OpenAPI support and validation features changed across .NET releases. Read `<TargetFramework>` and the framework docs for that version.
2. **Order middleware on purpose.** The pipeline runs in the order you register it.
3. **Validate at the edge, return ProblemDetails.** Clients get one consistent error shape; internals stay in logs.
4. **Do not invent security.** Use the built-in authentication and authorization handlers.
5. **Test through the host.** `WebApplicationFactory` exercises the real pipeline.

## Minimal APIs versus controllers

- Minimal APIs suit small, focused endpoints and keep the route and handler together. Use `TypedResults` for precise return types that also describe the response to OpenAPI.
- Controllers suit large surfaces with shared filters, model binding conventions or many actions. `[ApiController]` adds automatic 400 responses for invalid models.
- Pick one style per surface. Mixing them without a reason makes routing and filters hard to follow.

```csharp
var builder = WebApplication.CreateBuilder(args);
builder.Services.AddProblemDetails();
builder.Services.AddHealthChecks();

var app = builder.Build();

app.UseExceptionHandler();
app.UseStatusCodePages();
app.UseHttpsRedirection();
app.UseRouting();
app.UseCors("frontend");          // after routing, before auth
app.UseAuthentication();
app.UseAuthorization();

app.MapGet("/items/{id:guid}", async (Guid id, IItemStore store, CancellationToken ct) =>
    await store.FindAsync(id, ct) is { } item
        ? TypedResults.Ok(item)
        : TypedResults.NotFound())
   .RequireAuthorization();

app.MapHealthChecks("/health/live", new() { Predicate = _ => false });
app.MapHealthChecks("/health/ready");

app.Run();

public partial class Program { }   // lets WebApplicationFactory<Program> find the entry point
```

## Middleware order

A common safe order: exception handling, HSTS or HTTPS redirection, static files, routing, CORS, authentication, authorization, then endpoints. Exception handling must come first so it wraps everything after it. Verify your own additions against this list.

## Validation and errors

- Minimal APIs do not validate request bodies on their own in every version. Check your version's docs; add validation through an endpoint filter or a validation library when the framework does not provide it.
- Map domain exceptions to ProblemDetails in one place (`IExceptionHandler` in .NET 8 and later).
- Never return exception messages or stack traces to clients outside development.

## Authentication and configuration

- Use `AddAuthentication().AddJwtBearer(...)` for bearer tokens and `AddAuthorization` with named policies for rules.
- Put settings in `appsettings*.json`, environment variables (`Section__Key`) and user secrets in development. Never commit secrets.
- Bind typed settings with the options pattern and validate them at startup.

## OpenAPI and versioning

- Use the OpenAPI support that ships with your framework version, or the tool your project already uses. Confirm the package and the `Map` call for that version.
- For versioned routes, use the `Asp.Versioning` packages and state the version policy (URL segment, header or query) in one place.

## Testing

```csharp
public sealed class ItemsApiTests(WebApplicationFactory<Program> factory)
    : IClassFixture<WebApplicationFactory<Program>>
{
    [Fact]
    public async Task Missing_item_returns_404()
    {
        using var client = factory.CreateClient();
        var response = await client.GetAsync($"/items/{Guid.NewGuid()}");
        Assert.Equal(HttpStatusCode.NotFound, response.StatusCode);
    }
}
```

- Replace external dependencies with fakes in `WebApplicationFactory.WithWebHostBuilder`.
- Use a real database through containers for persistence tests; do not test SQL with fakes.

## Checklist

- [ ] Middleware order matches the list above.
- [ ] Every endpoint declares its authorization on purpose (`RequireAuthorization` or `AllowAnonymous`).
- [ ] Errors use ProblemDetails; no stack traces leak outside development.
- [ ] Options are validated at startup.
- [ ] Health endpoints separate liveness from readiness.

## Common pitfalls

- `UseAuthorization` placed before `UseAuthentication`: every request looks anonymous.
- `UseCors` placed after endpoints or before routing: preflight requests fail in confusing ways.
- Blocking calls such as `.Result` inside handlers: they starve the thread pool under load.
- Forgetting `CancellationToken` in handlers that call databases or HTTP clients.
- Registering `DbContext` or other scoped services as singletons.
- Using `app.Environment.IsDevelopment()` checks to switch security behaviour that must hold in production too.
