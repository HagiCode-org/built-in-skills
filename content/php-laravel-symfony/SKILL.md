---
name: php-laravel-symfony
description: >
  Build maintainable Laravel and Symfony applications: Form Requests/DTO validation, service container DI, Eloquent/Doctrine N+1 prevention, queued jobs, and thin controllers. Use when working on Laravel or Symfony codebases.
---

# PHP Laravel and Symfony patterns

## Purpose

Keep Laravel and Symfony controllers thin, queries N+1-free, and domain logic decoupled from HTTP.

## When to use

- Writing controllers, Form Requests, Eloquent models, Doctrine repositories, or queue jobs.

## Core principles

1. **Validate at the HTTP boundary** with Laravel FormRequest or Symfony `#[MapRequestPayload]`.
2. **Prevent N+1 queries.** Use eager loading (`with(...)` in Eloquent, `JOIN FETCH` in Doctrine) and `Model::preventLazyLoading()` in non-production.
3. **Keep controllers thin.** Delegate business workflows to action/service classes.
4. **Make queued jobs idempotent** and pass IDs, not serialized Eloquent models when stale state is risky.

## Workflow

1. Define FormRequest / DTO validation rules.
2. Check query count in feature tests.
3. Run `php artisan test` or `bin/phpunit`.

## Snippets

```php
// Eager load to avoid N+1
$orders = Order::query()
    ->with(['items:id,order_id,sku', 'customer:id,name'])
    ->latest()
    ->paginate(25);
```

## Checklist

- [ ] Mass-assignment protected (`$fillable` or explicit DTO mapping).
- [ ] No raw SQL string interpolation (use bound parameters).

## Common pitfalls

- **Calling `env()` outside `config/*.php` in Laravel**: returns `null` when config is cached.
