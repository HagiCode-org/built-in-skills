---
name: java-build-maven-gradle
description: >
  Manage Java builds with Maven and Gradle: wrapper scripts, BOMs/version catalogs, dependency hygiene, multi-module layouts, and static checks. Use when editing pom.xml, build.gradle(.kts), libs.versions.toml, or debugging Java build/dependency issues.
---

# Java build with Maven and Gradle

## Purpose

Keep Maven and Gradle builds reproducible, fast, and free of conflicting transitive dependency versions.

## When to use

- Configuring `pom.xml`, `build.gradle.kts`, or `gradle/libs.versions.toml`.
- Resolving classpath conflicts (`NoSuchMethodError`, `ClassNotFoundException`).
- Setting up multi-module builds or CI caching.

## Core principles

1. **Always run via the wrapper (`./mvnw` or `./gradlew`).** Never rely on a global Maven/Gradle version.
2. **Pin versions in one place.** Use Maven `<dependencyManagement>` BOMs or Gradle `libs.versions.toml`.
3. **Keep modules acyclic and small.** Separate API contracts from implementations.
4. **Enable toolchain targeting.** Configure `maven-compiler-plugin` `<release>` or Gradle `java.toolchain`.

## Workflow

1. Inspect dependencies with `./mvnw dependency:tree` or `./gradlew dependencies --configuration runtimeClasspath`.
2. Align conflicting transitive versions via BOMs or `dependencyManagement`.
3. Verify clean build with `./mvnw verify` or `./gradlew check`.

## Snippets

```toml
# gradle/libs.versions.toml
[versions]
junit = "5.11.4"

[libraries]
junit-bom = { module = "org.junit:junit-bom", version.ref = "junit" }
junit-jupiter = { module = "org.junit.jupiter:junit-jupiter" }
```

## Checklist

- [ ] Wrapper scripts (`mvnw`/`gradlew`) are committed and executable.
- [ ] Java toolchain / `--release` version is explicitly set.
- [ ] No duplicate/conflicting logging bindings (e.g. multiple SLF4J providers).

## Common pitfalls

- **Using `compile` / `implementation` for annotation processors**: use `annotationProcessor`.
- **Unpinned snapshot dependencies** in release branches.
