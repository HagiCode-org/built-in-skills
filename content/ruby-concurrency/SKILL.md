---
name: ruby-concurrency
description: >
  Handle concurrency in Ruby: GVL/GIL implications, Thread pools, Fiber/Async, connection_pool, and Ractor constraints. Use when writing concurrent Ruby or tuning Puma/Sidekiq workers.
---

# Ruby concurrency

## Purpose

Choose safe concurrency primitives in Ruby without exhausting database connections or sharing mutable state.

## When to use

- Using threads, `Async` fibers, or configuring Puma/Sidekiq concurrency.

## Core principles

1. **Understand the GVL:** MRI threads parallelize I/O, not CPU-bound Ruby code.
2. **Always use `ConnectionPool` or `ActiveRecord::Base.connection_pool.with_connection`** in manual threads.
3. **Never share mutable objects across threads without a `Mutex` or `Concurrent::*` structure.**

## Workflow

1. Size DB connection pool >= max threads per worker process.
2. Ensure spawned threads are joined and exceptions are propagated.

## Snippets

```ruby
threads = urls.map do |url|
  Thread.new(url) { |u| fetch_status(u) }
end
results = threads.map(&:value)
```

## Checklist

- [ ] Threads release DB connections when done.
- [ ] No unsynchronized writes to shared hashes or arrays.

## Common pitfalls

- **Spawning unbounded threads per request** instead of using a bounded pool.
