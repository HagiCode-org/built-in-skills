---
name: ruby-idioms
description: >
  Write idiomatic Ruby: frozen_string_literal, Enumerable pipelines, keyword arguments, Data.define, modules/mixins, and RuboCop hygiene. Use when writing or reviewing Ruby code.
---

# Ruby idioms

## Purpose

Write clear, expressive Ruby that favors composition, immutability, and standard Enumerable methods.

## When to use

- Writing or reviewing Ruby classes, scripts, or gems.

## Core principles

1. **Add `# frozen_string_literal: true`** at the top of Ruby files.
2. **Use keyword arguments** when a method takes more than two parameters or boolean flags.
3. **Prefer `Data.define` (Ruby 3.2+) for immutable value objects.**
4. **Avoid monkey-patching core classes** in application code; use Refinements or plain helper objects if needed.

## Workflow

1. Check `.ruby-version` / `Gemfile` for the Ruby version.
2. Run `bundle exec rubocop` to verify style and lint rules.

## Snippets

```ruby
# frozen_string_literal: true

Money = Data.define(:cents, :currency) do
  def initialize(cents:, currency:)
    raise ArgumentError, "negative cents" if cents.negative?
    super
  end
end
```

## Checklist

- [ ] `# frozen_string_literal: true` present.
- [ ] `rubocop` passes with no new offenses.

## Common pitfalls

- **Mutating default array/hash arguments** or rescuing `Exception` instead of `StandardError`.
