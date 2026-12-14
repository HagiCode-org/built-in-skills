---
name: py-error-handling
description: >
  Design Python error handling: a custom exception hierarchy, EAFP versus LBYL, exception chaining with raise from, when to log
  versus raise, resource cleanup, exception groups, and error boundaries in CLIs and services. Use when defining exceptions,
  wrapping a library error, writing a CLI entry point or HTTP handler, or reviewing try and except blocks. Triggers: custom
  exception, raise from, except Exception, bare except, logging.exception, ExceptionGroup, except*, exit code, error boundary.
---

# Python Error Handling

Raise specific exceptions, keep the cause, handle each error exactly once, and turn failures into clear output at the program's edges.

## When to use

- Defining the exceptions a package exposes to callers.
- Wrapping errors from a library, the filesystem or the network.
- Writing a CLI entry point, a web handler or a worker loop.
- Reviewing a pull request full of `try` blocks, broad `except` clauses or swallowed errors.

## Core principles

- Catch only what you can handle. Let unexpected errors propagate to a boundary that can report them.
- Preserve the cause. When you translate an error, chain it.
- Handle an error once. Either recover, or log it and stop, or re-raise. Logging and re-raising the same error produces duplicate log lines.
- Exceptions are for exceptional conditions, but Python idiom favours them over return-code checks for ordinary control flow such as missing keys.
- Check the Python version before using `add_note`, `ExceptionGroup` or `except*` (3.11+). Confirm `requires-python`.

## A custom hierarchy

```python
class AppError(Exception):
    """Base class for errors this package raises on purpose."""

class ConfigError(AppError):
    """Configuration is missing or invalid."""

class NotFoundError(AppError):
    def __init__(self, resource: str, key: str) -> None:
        super().__init__(f"{resource} {key!r} not found")
        self.resource = resource
        self.key = key
```

- One base class lets callers catch every package error with one `except`.
- Put structured data (ids, paths) on attributes, not only in the message. Keep the hierarchy shallow.

## Chaining

```python
from pathlib import Path

def load_config(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ConfigError(f"cannot read config at {path}") from exc
```

- `raise X from exc` records the original as the direct cause in the traceback.
- `raise X from None` hides the original on purpose. A bare `raise` re-raises unchanged; avoid `raise exc`.
- On 3.11+, `exc.add_note("while loading plugin 'x'")` adds context without changing the type.

## EAFP versus LBYL

```python
# EAFP: try the operation and handle failure
try:
    value = settings["timeout"]
except KeyError:
    value = 30

# LBYL: check first
value = settings["timeout"] if "timeout" in settings else 30
```

- Use EAFP when the failure is rare and the check would duplicate the work.
- Use LBYL to validate user input before a multi-step operation.
- Files suffer a race between check and use. Prefer EAFP there: `open()` and catch `FileNotFoundError`, instead of `exists()` then `open()`.

## Narrow catches and cleanup

- `contextlib.suppress(FileNotFoundError)` is for one specific, expected exception.
- For cleanup, use `with` or `try/finally`. A `return` inside `finally` swallows the active exception.

## Logging versus raising

```python
import logging

logger = logging.getLogger(__name__)

def sync(item_id: str) -> None:
    try:
        push(item_id)
    except TransientError:
        logger.warning("retrying %s", item_id)   # handled here, nothing re-raised
        push(item_id)
```

- Library code uses `logging.getLogger(__name__)` and never configures handlers.
- Use `logger.exception(...)` inside `except`, which records the traceback. Use lazy `%s` arguments, not f-strings.
- At the boundary, log once with the traceback and return a status. Do not log at every layer on the way up.

## Exception groups

`except*` (3.11+) handles the matching members of an `ExceptionGroup`, such as the one a `TaskGroup` raises, and re-raises the rest.

## CLI boundary

```python
import logging
import sys

logger = logging.getLogger(__name__)

def main(argv: list[str] | None = None) -> int:
    try:
        run(argv or sys.argv[1:])
    except ConfigError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        return 130
    except Exception:
        logger.exception("unexpected failure")
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
```

Map expected errors to short messages and exit codes. Show the traceback only for unexpected ones.

## Service boundary

Map domain exceptions to response codes in one handler. Return a stable error body with a request id, never a traceback or internal path.

## Checklist

- [ ] Package errors derive from one base class
- [ ] Every translated error uses `raise ... from`
- [ ] No bare `except:`; `except Exception` only at a boundary
- [ ] Each error is logged or re-raised, not both
- [ ] Cleanup uses `with` or `finally`
- [ ] CLI exit codes and service error bodies are documented

## Common pitfalls

- `except Exception: pass` hides real failures. Narrow the type or log it.
- Catching `BaseException` (or a bare `except`) also catches `KeyboardInterrupt` and `SystemExit`.
- Using `assert` to check arguments; it disappears under `python -O`.
- Raising a generic `Exception("...")`, which callers cannot catch selectively.
- Putting a secret or a full request body in an exception message that gets logged.
