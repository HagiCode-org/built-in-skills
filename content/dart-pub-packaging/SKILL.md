---
name: dart-pub-packaging
description: >
  Manage Dart/Flutter packages with pubspec.yaml, analysis_options.yaml, pub workspaces, and dart pub get/outdated. Use when configuring pubspec.yaml or lint rules.
---

# Dart pub and packaging

## Purpose

Keep Dart package constraints, lints, and assets cleanly declared.

## When to use

- Editing `pubspec.yaml` or `analysis_options.yaml`.

## Core principles

1. **Commit `pubspec.lock` for apps;** omit it for library packages.
2. **Use `flutter_lints` or `very_good_analysis`** in `analysis_options.yaml`.

## Workflow

1. Run `dart pub get` and `dart analyze`.

## Snippets

```yaml
environment:
  sdk: ^3.5.0
dev_dependencies:
  lints: ^5.0.0
  test: ^1.25.0
```

## Checklist

- [ ] `dart analyze` passes with strict lints.

## Common pitfalls

- **Putting `test` or `lints` in `dependencies` instead of `dev_dependencies`**.
