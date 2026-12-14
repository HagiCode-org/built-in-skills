---
name: py-idioms
description: >
  Write idiomatic, typed Python: dataclasses, type hints checked by mypy or pyright, comprehensions versus loops, context managers,
  pathlib, iterators and generators, naming, and avoiding mutable defaults. Use when writing or reviewing Python code, adding type
  annotations, or refactoring loops and file handling. Triggers: pythonic, dataclass, type hints, mypy, pyright, pathlib,
  context manager, generator, mutable default, PEP 8, typing Protocol, TypedDict.
---

# Python Idioms and Typing

Write Python that reads plainly, uses the standard library before reinventing it, and is checked by a type checker in CI.

## When to use

- Writing new modules, or reviewing a change for readability and correctness.
- Adding type hints to existing code, or turning on mypy or pyright.
- Refactoring loops, file handling or data containers.

## Core principles

- Use the standard library first: `pathlib`, `dataclasses`, `itertools`, `collections`, `functools`, `enum`.
- Annotate public functions and keep `Any` out. Let the checker infer locals.
- Choose the readable form. A comprehension is good for a pure mapping; a loop is better for side effects or multi-step logic.
- Confirm the language level. Read `requires-python` in pyproject.toml, and check the release notes before using `match`, `Self`, `StrEnum`, `zip(strict=True)` or `except*`, which need 3.10 or 3.11+.

## Dataclasses

```python
from dataclasses import dataclass, field

@dataclass(frozen=True, slots=True)
class Job:
    name: str
    tags: tuple[str, ...] = ()

@dataclass
class Batch:
    jobs: list[Job] = field(default_factory=list)
```

- `frozen=True` for values that should not change; `slots=True` saves memory (Python 3.10+).
- Mutable defaults use `field(default_factory=...)`. Never write `jobs: list[Job] = []`.

## Mutable default arguments

```python
def add_item(item: int, bucket: list[int] | None = None) -> list[int]:
    if bucket is None:
        bucket = []
    bucket.append(item)
    return bucket
```

Default values are evaluated once, at definition time. A shared list default accumulates state across calls.

## Type hints and checkers

```python
from collections.abc import Iterable, Iterator
from typing import Protocol, TypedDict

class Closeable(Protocol):
    def close(self) -> None: ...

class Config(TypedDict):
    host: str
    port: int

def read_lines(paths: Iterable[str]) -> Iterator[str]:
    for path in paths:
        yield path
```

- Use built-in generics (`list[int]`, `dict[str, int]`) on Python 3.9+, and `X | None` on 3.10+.
- Use `collections.abc` for parameter types, which accept any iterable.
- `Protocol` describes structure without inheritance; `TypedDict` describes dict shapes such as parsed JSON.
- Run mypy in strict mode for new code (`mypy --strict`) or pyright in its strict mode. Start with the default if the codebase is untyped, and tighten by module.

## Pathlib and context managers

```python
from pathlib import Path

CONFIG = Path(__file__).resolve().parent / "config.toml"
text = CONFIG.read_text(encoding="utf-8")

with CONFIG.open("rb") as fh:
    header = fh.read(4)
```

- Always pass `encoding="utf-8"` for text files.
- Use `with` for any resource with a close or release step: files, locks, connections, temporary directories.

## Iterators and generators

```python
from collections.abc import Iterator
from typing import BinaryIO

def read_chunks(fh: BinaryIO, size: int = 65_536) -> Iterator[bytes]:
    while chunk := fh.read(size):
        yield chunk
```

- A generator processes one item at a time, so large files do not load into memory.
- `zip(a, b, strict=True)` (3.10+) raises when lengths differ instead of truncating silently.
- `enumerate(items, start=1)` replaces manual counters.

## Comprehensions and loops

```python
active = [u.name for u in users if u.active]          # pure mapping: fine
counts = Counter(event.kind for event in events)      # use the stdlib
for user in users:                                    # side effects: a loop
    send_welcome(user)
```

Avoid nested comprehensions with more than one `for` and an `if`; break them into named steps.

## Naming and style

- `snake_case` for functions and variables, `PascalCase` for classes, `UPPER_SNAKE` for constants, a leading underscore for internal names.
- Avoid single-letter names except loop indices and well-known math symbols; never `l`, `O` or `I`.
- Use `enum.Enum`, or `StrEnum` (3.11+), for a fixed set of named values rather than string constants.
- Format with one tool (Ruff format or Black) and lint with Ruff; do not argue style in review.

## Checklist

- [ ] Public functions have annotations; no bare `Any` or missing returns
- [ ] Mypy or pyright passes in CI at the agreed strictness
- [ ] No mutable default arguments
- [ ] Files opened with `with`, `pathlib`, and an explicit encoding
- [ ] Datetimes are timezone-aware (`datetime.now(timezone.utc)`)

## Common pitfalls

- `except:` catches `KeyboardInterrupt` and `SystemExit`; catch `Exception` or something narrower.
- Late-binding closures in loops: `lambda: i` captures the variable, not the value. Bind with a default argument or `functools.partial`.
- Modifying a list while iterating over it. Build a new list or iterate over a copy.
- `datetime.utcnow()` is deprecated in recent Python versions; use `datetime.now(timezone.utc)`.
- Comparing with `is` for values like strings or ints. Use `==`; `is` is for `None`, sentinels and identity.
- `assert` for input validation: assertions are stripped under `python -O`. Raise an exception instead.
