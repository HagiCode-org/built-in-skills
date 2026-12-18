---
name: swift-swiftui-patterns
description: >
  Build clean SwiftUI views: @Observable / @State / @Binding ownership, small composable views, NavigationStack, and accessibility modifiers. Use when building or reviewing SwiftUI interfaces.
---

# SwiftUI patterns

## Purpose

Keep SwiftUI state ownership single-sourced and view bodies small, fast, and accessible.

## When to use

- Creating or refactoring SwiftUI views and view models.
- Fixing unnecessary re-renders or state desynchronization.

## Core principles

1. **Own local value state with `@State`, pass downward with `let` or `@Binding`.**
2. **Use `@Observable` (iOS 17+/macOS 14+) for reference-type models** instead of `ObservableObject` where target OS allows.
3. **Keep `body` pure and small.** Extract subviews as separate `struct`s, not computed `var`s that bloat diffing.
4. **Use `.task` instead of `.onAppear { Task { ... } }`** so SwiftUI cancels async work when the view disappears.

## Workflow

1. Identify source of truth for each piece of state.
2. Break large `body` properties into small `View` structs.
3. Add `.accessibilityLabel` / `.accessibilityHint` for icon-only controls.

## Snippets

```swift
struct ProfileView: View {
    let userId: String
    @State private var profile: Profile?

    var body: some View {
        Group {
            if let profile {
                Text(profile.name)
            } else {
                ProgressView()
            }
        }
        .task(id: userId) {
            profile = try? await loadProfile(userId)
        }
    }
}
```

## Checklist

- [ ] Async work uses `.task` for automatic cancellation.
- [ ] No heavy synchronous work inside `body`.

## Common pitfalls

- **Creating `@StateObject` / `@State` from external parameters inside `init`**.
