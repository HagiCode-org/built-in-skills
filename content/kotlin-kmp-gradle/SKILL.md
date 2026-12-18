---
name: kotlin-kmp-gradle
description: >
  Configure Kotlin Gradle DSL (build.gradle.kts), version catalogs, compiler options, and Kotlin Multiplatform (KMP) expect/actual targets. Use when setting up Kotlin builds, KMP shared modules, or Gradle plugins.
---

# Kotlin Gradle and Multiplatform

## Purpose

Keep Kotlin Gradle builds fast, declarative, and cleanly separated between common and platform-specific code.

## When to use

- Editing `build.gradle.kts` or `settings.gradle.kts`.
- Structuring Kotlin Multiplatform `commonMain` / `androidMain` / `iosMain` / `jvmMain` source sets.

## Core principles

1. **Use `gradle/libs.versions.toml`** for centralized dependency and plugin versions.
2. **Use `kotlin { jvmToolchain(21) }`** instead of manual source/target compatibility.
3. **Keep `expect`/`actual` minimal in KMP.** Prefer common interfaces with platform implementations injected via DI.

## Workflow

1. Configure `kotlin-dsl` and version catalog in `settings.gradle.kts`.
2. Enable configuration cache and build cache in `gradle.properties`.
3. Run `./gradlew check` across configured targets.

## Snippets

```kotlin
kotlin {
    jvmToolchain(21)
    compilerOptions {
        allWarningsAsErrors.set(true)
    }
}
```

## Checklist

- [ ] Version catalog used for all dependencies.
- [ ] JVM toolchain pinned.
- [ ] Platform-specific code isolated from `commonMain`.

## Common pitfalls

- **Using `kotlin-android-extensions`** (deprecated) or outdated `jvmTarget` strings.
