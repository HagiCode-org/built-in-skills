---
name: php-modern-idioms
description: >
  Write modern typed PHP (8.2/8.3/8.4): declare(strict_types=1), constructor property promotion, readonly classes, backed enums, match expressions, and named arguments. Use when writing or reviewing PHP code.
---

# Modern PHP idioms

## Purpose

Write strict, type-safe modern PHP that catches bugs at static analysis time rather than runtime.

## When to use

- Writing new PHP classes, DTOs, or services.
- Modernizing legacy untyped PHP code.

## Core principles

1. **Start every PHP file with `declare(strict_types=1);`.**
2. **Type every parameter, property, and return value.** Prefer `readonly` classes/properties for DTOs.
3. **Use backed `enum`s and `match`** instead of magic strings and loose `switch` statements.
4. **Use `===` and `!==`**; never rely on loose `==` comparisons.

## Workflow

1. Check `composer.json` for the minimum PHP version.
2. Use constructor property promotion with `private readonly` dependencies.
3. Run project formatter/linter (Pint or PHP-CS-Fixer) and PHPStan.

## Snippets

```php
<?php
declare(strict_types=1);

enum OrderStatus: string {
    case Pending = 'pending';
    case Paid = 'paid';
}

final readonly class CreateOrderDto {
    public function __construct(
        public string $customerId,
        public int $amountCents,
    ) {}
}
```

## Checklist

- [ ] `declare(strict_types=1);` present in new files.
- [ ] Strict comparisons (`===`, `in_array(..., true)`) used throughout.
- [ ] No dynamic variable variables or `extract()`.

## Common pitfalls

- **`in_array($val, $arr)` without `true` third argument**: performs loose comparison.
- **Using `empty()` on strings/numbers** where `'0'` is treated as empty.
