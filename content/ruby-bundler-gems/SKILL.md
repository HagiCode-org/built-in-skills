---
name: ruby-bundler-gems
description: >
  Manage Ruby dependencies and gems with Bundler: Gemfile, Gemfile.lock, .gemspec, bundle exec, and YARD/RBS documentation. Use when editing Gemfiles, gemspecs, or resolving bundle conflicts.
---

# Ruby Bundler and gems

## Purpose

Keep Ruby dependency resolution reproducible and gem metadata clean.

## When to use

- Updating `Gemfile`, `*.gemspec`, or debugging Bundler version conflicts.

## Core principles

1. **Always prefix commands with `bundle exec`** (or use binstubs).
2. **Commit `Gemfile.lock` for apps;** specify loose runtime constraints in `.gemspec` for libraries.
3. **Separate `:development, :test` groups** from production gems.

## Workflow

1. Run `bundle check || bundle install`.
2. Run `bundle exec bundler-audit check --update` if available.

## Snippets

```ruby
source "https://rubygems.org"
ruby "~> 3.3.0"

gem "rack", "~> 3.0"

group :development, :test do
  gem "rspec", "~> 3.13"
  gem "rubocop", "~> 1.65", require: false
end
```

## Checklist

- [ ] `Gemfile.lock` is in sync with `Gemfile`.
- [ ] No unnecessary gems loaded in production.

## Common pitfalls

- **Running `gem install` globally** instead of `bundle install`.
