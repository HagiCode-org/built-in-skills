---
name: ruby-rails-patterns
description: >
  Build maintainable Rails apps: thin controllers, service/form objects, ActiveRecord N+1 prevention (includes/strict_loading), safe migrations, and background jobs. Use when working on Rails models, controllers, or migrations.
---

# Ruby on Rails patterns

## Purpose

Keep Rails codebases modular, N+1-free, and safe for zero-downtime migrations.

## When to use

- Writing Rails controllers, ActiveRecord queries, migrations, or ActiveJob classes.

## Core principles

1. **Prevent N+1 queries** with `includes` / `preload` and enable `strict_loading` in dev/test.
2. **Keep callbacks minimal.** Avoid callbacks that trigger external HTTP calls or side effects across models.
3. **Use `strong_parameters` (`params.expect` in Rails 8 / `params.require.permit`)** on every controller input.
4. **Pass record IDs (not objects) to ActiveJob** and handle missing records gracefully.

## Workflow

1. Check `db/schema.rb` and indexes before writing new queries.
2. Run `bundle exec rails test` or `bundle exec rspec`.

## Snippets

```ruby
class OrdersController < ApplicationController
  def index
    @orders = Order.includes(:line_items).where(user: current_user).order(created_at: :desc)
  end
end
```

## Checklist

- [ ] Foreign keys and queried columns are indexed.
- [ ] No raw SQL string interpolation in `.where(...)`.

## Common pitfalls

- **Using `Model.all.each`** on large tables instead of `find_each`.
