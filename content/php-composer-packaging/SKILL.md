---
name: php-composer-packaging
description: >
  Manage PHP packages with Composer: composer.json, PSR-4 autoloading, semver constraints, composer.lock, scripts, and optimize-autoloader. Use when configuring composer.json or debugging autoloading/dependency resolution.
---

# PHP Composer packaging

## Purpose

Keep PHP dependencies reproducible and PSR-4 autoloading clean across dev and production.

## When to use

- Editing `composer.json`, adding packages, or configuring production builds.

## Core principles

1. **Commit `composer.lock` for applications;** omit it for libraries.
2. **Use PSR-4 autoloading** matching directory structure and namespaces.
3. **Run `composer install --no-dev --optimize-autoloader`** in production images.

## Workflow

1. Run `composer validate --strict`.
2. Run `composer audit` to check known vulnerabilities.

## Snippets

```json
{
  "autoload": { "psr-4": { "App\\": "src/" } },
  "autoload-dev": { "psr-4": { "Tests\\": "tests/" } }
}
```

## Checklist

- [ ] `composer validate --strict` passes.
- [ ] Dev-only tools (PHPUnit, PHPStan) are in `require-dev`, not `require`.

## Common pitfalls

- **Running `composer update` in CI** instead of `composer install`.
