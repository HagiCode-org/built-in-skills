---
name: php-static-analysis
description: >
  Configure and fix PHPStan (level 8/max), Psalm, Rector, and PHP-CS-Fixer/Laravel Pint: generics in PHPDoc, narrowing, and baseline hygiene. Use when adding static analysis or resolving PHPStan/Psalm errors.
---

# PHP static analysis

## Purpose

Achieve high-level PHPStan/Psalm safety using accurate types and PHPDoc generics without suppressing real bugs.

## When to use

- Setting up `phpstan.neon` or `psalm.xml`, or fixing type errors.

## Core principles

1. **Fix the root type rather than adding `@phpstan-ignore`.**
2. **Annotate collection element types** with PHPDoc (`list<User>`, `array<string, int>`).
3. **Keep baselines shrinking**, never growing for new code.

## Workflow

1. Run `vendor/bin/phpstan analyse`.
2. Add precise return/parameter types and PHPDoc shapes.
3. Run `vendor/bin/pint --test` or `php-cs-fixer fix --dry-run`.

## Snippets

```php
/**
 * @param list<int> $ids
 * @return array<int, User>
 */
public function indexById(array $ids): array { ... }
```

## Checklist

- [ ] PHPStan passes with zero new baseline entries.
- [ ] Code style check passes.

## Common pitfalls

- **Using `mixed` everywhere** to silence PHPStan instead of typing the shape.
