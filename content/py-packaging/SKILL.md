---
name: py-packaging
description: >
  Package and ship Python projects: pyproject.toml metadata, build backends, venv with uv or pip, dependency ranges versus lock
  files, console entry points, sdist and wheel builds, verification, and PyPI publishing with trusted publishing. Use when creating
  a pyproject, changing dependencies, building a release, or setting up a PyPI workflow. Triggers: pyproject.toml, build backend,
  hatchling, setuptools, uv, pip install -e, entry point, wheel, sdist, PyPI, trusted publishing, src layout, py.typed.
---

# Python Packaging and Environments

Declare a project once in `pyproject.toml`, build it reproducibly, verify the artifacts, and publish without long-lived credentials.

## When to use

- Creating a new Python project, or moving one off `setup.py` or `setup.cfg`.
- Changing dependencies, Python version support or entry points.
- Building a release wheel and sdist, or setting up a publishing workflow.
- Choosing between uv and pip for local work and CI.

## Core principles

- `pyproject.toml` is the single source of metadata (PEP 621). Do not keep a second copy in `setup.py`.
- Libraries declare ranges; applications lock exact versions. Never pin exact versions in a library's dependencies.
- Build artifacts from a clean checkout, and test the built wheel, not the source tree.
- Check your build backend's docs for supported metadata, such as the license expression format (PEP 639). Support differs across backend versions.

## pyproject.toml for a library

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "mypkg"
version = "0.3.0"
description = "Parse and validate example records"
readme = "README.md"
requires-python = ">=3.10"
dependencies = ["httpx>=0.27,<1"]
classifiers = ["Typing :: Typed"]

[project.optional-dependencies]
dev = ["pytest>=8", "mypy>=1.10"]

[project.scripts]
mypkg = "mypkg.cli:main"

[tool.hatch.build.targets.wheel]
packages = ["src/mypkg"]
```

- Setuptools users need `requires = ["setuptools>=61"]` for PEP 621 metadata; check the setuptools docs for newer metadata options.
- `requires-python` is the floor you test. Update it when you drop a version, and treat that as a breaking change.
- `[project.scripts]` creates a console command on install, pointing at a function that returns an int or None.
- Add `py.typed` (an empty file) inside the package if the library ships type hints, and confirm it is in the wheel.

## Environments with uv or pip

```bash
# uv (fast resolver; lock file)
uv sync                     # create .venv and install locked dependencies
uv add httpx                # add a runtime dependency and update the lock
uv run pytest               # run a command inside the project environment
uv lock --check             # fail CI if the lock file is out of date

# pip (standard tooling)
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
```

- Use the same Python version locally and in CI. Pin it (`.python-version` for uv) for applications.
- Check whether your CI installs from the lock file. Installing from ranges in CI gives different results from a developer machine.

## Dependency pinning

- Library: ranges with a known-good lower bound. Upper bounds only for known breaks, since they block users' upgrades.
- Application or service: a lock file (`uv.lock`, or `pip-compile` output with hashes) committed to the repository.
- Constraints files help pin transitive packages for a shared environment without making a library stricter.

## Build and verify

```bash
python -m pip install build twine check-wheel-contents
rm -rf dist
python -m build                       # creates sdist and wheel in dist/
twine check dist/*                    # validates the metadata and README rendering
check-wheel-contents dist/*.whl       # looks for missing or stray files
python -m venv "$(mktemp -d)/wheel-test"   # clean environment outside the project
```

Install the wheel into a clean environment and run `mypkg --help` plus a short import test. That is the artifact users receive.

## Trusted publishing to PyPI

On pypi.org (and TestPyPI for a dry run), add a trusted publisher for the project: repository owner, repository name, workflow file name and, optionally, a GitHub environment. Then:

```yaml
name: publish
on:
  release:
    types: [published]
permissions:
  contents: read
jobs:
  pypi:
    runs-on: ubuntu-latest
    environment: pypi
    permissions:
      id-token: write          # OIDC identity for PyPI; no API token stored
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: python -m pip install build
      - run: python -m build
      - uses: pypa/gh-action-pypi-publish@release/v1
```

- Publish to TestPyPI first by setting the action's `repository-url` input, then install from it in a clean environment.
- Use a GitHub environment with required reviewers to gate the real upload.
- Check the action's README for its current inputs and minimum versions.

## Versions and artifacts

- Version strings follow PEP 440 (`1.2.0`, `1.2.0rc1`, `1.2.0.post1`). PyPI rejects local versions such as `1.2.0+build5`.
- A wheel is a prebuilt, installable artifact; an sdist is the source archive used to build when no wheel matches. Ship both.
- Git-tag-derived versions (for example with hatch-vcs) reduce manual bumps; make sure shallow CI clones still produce the right version.
- Delete old `dist/` contents before building, or stale files get uploaded.

## Checklist

- [ ] Metadata lives only in `pyproject.toml`; `requires-python` is set
- [ ] Library dependencies are ranges; applications commit a lock file
- [ ] Entry points point at real functions and are tested
- [ ] `py.typed` present for typed libraries, and in the wheel
- [ ] `twine check` and a clean-environment install pass before upload
- [ ] Publishing uses trusted publishing, not a stored token

## Common pitfalls

- Flat layout with the package at the repository root, so tests import the source directory instead of the installed package.
- Forgetting `packages` or include rules, so the wheel ships without data files or the package itself.
- An unbounded `requires-python` or missing one, so installs fail on old interpreters at runtime instead of at install time.
- Pinning `==` in a library, which forces the same pins on every downstream project.
- Using `python setup.py` commands; they are deprecated in favour of build frontends.
- Uploading a stale `dist/` directory with an old version.
