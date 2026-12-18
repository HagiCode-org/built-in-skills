---
name: swift-package-manager
description: >
  Manage Swift packages with Package.swift: targets, products, platform minimums, Swift 6 language modes, resources, and Package.resolved. Use when creating or configuring SwiftPM packages.
---

# Swift Package Manager

## Purpose

Keep `Package.swift` clean, minimal, and compatible across Linux and Apple platforms.

## When to use

- Editing `Package.swift`, adding dependencies, or splitting targets.

## Core principles

1. **Pin dependency versions with `.upToNextMajor(from:)`** and commit `Package.resolved` for executables/apps.
2. **Separate public library targets from executable and test targets.**
3. **Declare `platforms` minimums explicitly** when using Apple-only APIs.

## Workflow

1. Run `swift package resolve` and `swift build`.
2. Run `swift test` to verify all targets compile and pass.

## Snippets

```swift
// swift-tools-version: 6.0
import PackageDescription

let package = Package(
    name: "CoreKit",
    platforms: [.macOS(.v14), .iOS(.v17)],
    products: [.library(name: "CoreKit", targets: ["CoreKit"])],
    targets: [
        .target(name: "CoreKit"),
        .testTarget(name: "CoreKitTests", dependencies: ["CoreKit"]),
    ]
)
```

## Checklist

- [ ] `swift-tools-version` header is on line 1 of `Package.swift`.
- [ ] Test targets depend only on the targets they test.

## Common pitfalls

- **Importing UIKit/AppKit without `#if canImport(...)`** in cross-platform packages.
