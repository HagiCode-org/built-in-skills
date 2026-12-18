---
name: scala-build-sbt-mill
description: >
  Configure sbt and Mill builds: build.sbt, crossScalaVersions, libraryDependencies, scalafmt, and multi-project wiring. Use when editing build.sbt, build.sc, or resolving Scala dependencies.
---

# Scala builds with sbt and Mill

## Purpose

Keep Scala builds fast, modular, and free of binary-incompatibility (`_2.13` vs `_3`) conflicts.

## When to use

- Editing `build.sbt`, `project/build.properties`, or `build.sc`.

## Core principles

1. **Pin `sbt.version` in `project/build.properties`.**
2. **Use `%%` for Scala dependencies** and `%` for Java dependencies.
3. **Enable `scalafmtOnCompile` or CI `scalafmtCheckAll`.**

## Workflow

1. Run `sbt test` (or `mill __.test`).

## Snippets

```scala
ThisBuild / scalaVersion := "3.5.2"
lazy val root = (project in file("."))
  .settings(
    name := "service",
    libraryDependencies += "org.scalameta" %% "munit" % "1.0.2" % Test
  )
```

## Checklist

- [ ] `sbt test` and `scalafmtCheckAll` pass.

## Common pitfalls

- **Mixing Scala 2.13 and Scala 3 artifacts** without `CrossVersion.for3Use2_13`.
