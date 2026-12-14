---
name: py-testing
description: >
  Write Python tests with pytest: fixtures and scopes, parametrization, mocking at boundaries, tmp_path and monkeypatch, async tests,
  coverage, property-based tests with Hypothesis, and test layout. Use when adding or fixing pytest tests, designing conftest.py,
  mocking an external call, or making a suite faster and less flaky. Triggers: pytest, fixture, conftest, parametrize, monkeypatch,
  tmp_path, mock.patch, pytest-asyncio, coverage, hypothesis, flaky test.
---

# Python Testing with pytest

Keep tests fast, isolated and readable, and mock only at the edges of the system.

## When to use

- Adding tests to a Python package or service.
- Designing shared fixtures and `conftest.py`.
- Mocking a network, clock, filesystem or third-party call.
- Testing async code, measuring coverage, or chasing a flaky test.

## Core principles

- Test through the public interface. Internal helpers are covered by the behaviour they support.
- Mock boundaries, not collaborators you own. A small in-memory fake is often clearer than a mock with many expectations.
- Each test builds its own state. Wider fixture scopes are for expensive, read-only resources.
- Check the pytest version (`pytest --version`) and plugin versions before copying options. Plugins such as pytest-asyncio have changed their modes across releases.

## Layout

Use `src/mypkg/` for code and `tests/` (with `conftest.py`, `test_*.py`, and an `integration/` subfolder if needed). Install the package in editable mode (`pip install -e .` or `uv sync`) so tests import the installed code, not the working directory.

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-ra --strict-markers"
xfail_strict = true
```

## Fixtures

```python
# tests/conftest.py
import pytest
from mypkg.store import Store

@pytest.fixture
def store(tmp_path):
    path = tmp_path / "db.json"
    path.write_text("{}", encoding="utf-8")
    return Store(path)

@pytest.fixture(scope="session")
def sample_corpus():
    return load_corpus()  # read-only, safe to share
```

- The default scope is `function`. Widen it only for read-only or costly resources.
- Put fixtures used by many files in `conftest.py`; keep single-file fixtures in the test module.
- Use `yield` for teardown.

## Parametrization and error checks

```python
import pytest
from mypkg.parse import parse_port

@pytest.mark.parametrize(
    ("raw", "expected"),
    [("80", 80), ("65535", 65535)],
    ids=["http", "max"],
)
def test_parse_port_accepts(raw, expected):
    assert parse_port(raw) == expected

def test_parse_port_rejects_zero():
    with pytest.raises(ValueError, match="port"):
        parse_port("0")
```

- Use `ids` so failures name the case.
- `pytest.raises` with `match` checks the message, so a wrong error with the same type still fails.

## Mocking at the boundary

```python
from unittest.mock import patch
from mypkg.client import fetch_status

def test_fetch_status_handles_timeout():
    with patch("mypkg.client.httpx.get", side_effect=TimeoutError) as get:
        assert fetch_status("https://example.test") is None
    get.assert_called_once()
```

- Patch the name where the code under test looks it up (`mypkg.client.httpx.get`), not where it is defined.
- Use `autospec=True` (or `create_autospec`) so a signature change breaks the test.
- With the `pytest-mock` plugin, the `mocker` fixture does the same with automatic cleanup.

```python
def test_reads_token_from_env(monkeypatch):
    monkeypatch.setenv("API_TOKEN", "t-123")
    assert load_token() == "t-123"

def test_writes_report(tmp_path):
    out = tmp_path / "report.csv"
    write_report(out, rows=[])
    assert out.read_text(encoding="utf-8") == "name\n"
```

`monkeypatch` restores changes automatically. `tmp_path` is a fresh directory per test.

## Async tests

With pytest-asyncio, mark tests with `@pytest.mark.asyncio` or set its `asyncio_mode` in config, following the docs for your plugin version. Bound awaited calls with a timeout so a hang fails fast.

## Property-based tests

```python
from hypothesis import given, strategies as st
from mypkg.normalise import normalise_name

@given(st.text())
def test_normalise_is_idempotent(s):
    assert normalise_name(normalise_name(s)) == normalise_name(s)
```

Hypothesis shrinks failures to a minimal case. Use it for invariants such as idempotence and round-trips.

## Running and coverage

```bash
pytest -x --lf                       # stop at first failure, rerun last failures
pytest --cov=mypkg --cov-report=term-missing --cov-fail-under=85
```

Coverage shows lines that never ran, not whether assertions are meaningful.

## Checklist

- [ ] Tests import the installed package (src layout)
- [ ] External calls are patched or faked at the boundary
- [ ] No test writes outside `tmp_path`
- [ ] Parametrized cases have readable ids
- [ ] `xfail` markers are strict, and each has a reason
- [ ] Random and time inputs are seeded or injected

## Common pitfalls

- Session-scoped fixtures that a test mutates, so later tests see changed state.
- Tests that depend on the current date or time zone. Inject the clock.
- Comparing floats with `==`. Use `pytest.approx`.
- `pytest.skip` or `xfail` used to hide a failure with no ticket.
- Mocking the unit under test, so the test asserts the mock rather than the behaviour.
- Tests that pass only because of import order or a file left in the working directory.
