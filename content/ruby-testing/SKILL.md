---
name: ruby-testing
description: >
  Test Ruby and Rails with RSpec, Minitest, FactoryBot, and WebMock/VCR: fast unit specs, request specs, avoiding mystery guests, and deterministic time. Use when writing or fixing Ruby tests.
---

# Ruby testing

## Purpose

Write clear, fast RSpec or Minitest suites with deterministic time and stubbed external HTTP.

## When to use

- Writing RSpec (`describe`/`it`) or Minitest tests.

## Core principles

1. **Disable real external HTTP in tests** with WebMock.
2. **Use `travel_to` / `Timecop` cleanly** and reset after each example.
3. **Prefer `build_stubbed` over `create`** in unit specs when DB persistence is unnecessary.

## Workflow

1. Run `bundle exec rspec` or `bundle exec rails test`.

## Snippets

```ruby
RSpec.describe PriceCalculator do
  it "applies percentage discount" do
    expect(described_class.apply(cents: 1000, percent: 15)).to eq(850)
  end
end
```

## Checklist

- [ ] Tests pass in random order (`--order random`).
- [ ] No live network calls in test runs.

## Common pitfalls

- **Deep `let` chains** that obscure test setup.
