---
name: php-testing
description: >
  Test PHP with Pest and PHPUnit: feature vs unit tests, database transactions/RefreshDatabase, factories, HTTP faking, and data providers. Use when writing or debugging PHP tests.
---

# PHP testing

## Purpose

Write fast, isolated Pest or PHPUnit tests with clean HTTP and database boundaries.

## When to use

- Writing unit or feature tests in Pest or PHPUnit.

## Core principles

1. **Isolate DB state per test** (`RefreshDatabase` or transaction rollback).
2. **Fake external HTTP/mail/queues** (`Http::fake()`, `Queue::fake()`).
3. **Use datasets / data providers** for boundary cases.

## Workflow

1. Run `vendor/bin/pest` or `vendor/bin/phpunit`.
2. Verify no real network calls are made during tests.

## Snippets

```php
it('rejects negative totals', function (int $amount) {
    expect(fn () => new Money($amount, 'USD'))->toThrow(InvalidArgumentException::class);
})->with([-1, -100]);
```

## Checklist

- [ ] Tests pass in random/parallel order without shared state.
- [ ] External HTTP calls are faked.

## Common pitfalls

- **Testing framework internals** instead of application behavior.
