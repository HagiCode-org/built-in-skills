---
name: expo-workflow
description: >
  Build and maintain React Native apps with Expo: project setup, Expo Router navigation, app config and config plugins, development builds versus Expo Go, EAS Build and EAS Update, environment variables and secrets, permissions, native module decisions, and debugging.
  Use when creating or changing an Expo app, adding a native module, setting up EAS builds or over-the-air updates, or diagnosing an Expo build or runtime problem.
  Trigger phrases: Expo, Expo Router, EAS Build, EAS Update, expo-dev-client, config plugin, expo prebuild, React Native project, 移动端 Expo.
---

# Expo workflow

Expo is a framework and set of tools on top of React Native. This skill gives the working process for an Expo app. Expo's APIs and CLI change between SDK versions, so before writing code, check the installed SDK version in `package.json` and the matching docs at docs.expo.dev. Do not copy command flags or config keys from memory when the project's SDK may differ.

## When to use

- Creating a new Expo app or changing an existing one's routing, config or dependencies.
- Adding a library that needs native code, or deciding whether it is needed at all.
- Setting up or debugging EAS Build, EAS Update, submissions or environment profiles.
- Diagnosing a failing build, a red screen, a version mismatch, or behavior that differs between Expo Go and a built app.

## Setup

1. Create the app with the current Expo template (`npx create-expo-app@latest`) or add Expo to an existing React Native project following the upgrade docs.
2. Add packages with `npx expo install <package>`, which picks versions compatible with the installed SDK. Do not use a bare `npm install` for Expo-managed native packages.
3. Run `npx expo-doctor` after dependency changes and fix what it reports.
4. Commit the lockfile and the app config. Decide up front whether native folders (`ios/`, `android/`) are committed or generated, and document that choice.

## Routing with Expo Router

- Routes are files under `app/`. `_layout.tsx` files define navigators (Stack, Tabs, Drawer); route groups in parentheses such as `(tabs)` organize layout without changing the URL.
- Dynamic segments use brackets, for example `app/item/[id].tsx`. Read them with the router's params hook.
- Keep screens thin: data loading and business logic live in hooks or modules, not in layout files.
- Deep links follow the route structure. Set the app scheme in config and test a link on a device before relying on it.

## App config and config plugins

- Use `app.config.ts` when config depends on environment; use static `app.json` when it does not.
- Native changes (Info.plist keys, Android manifest entries, entitlements, build settings) go through config plugins, not by editing generated native folders by hand. If the project keeps native folders, record that and regenerate deliberately with `npx expo prebuild`.
- Plugins that need permissions or capabilities must be listed in config so a clean prebuild reproduces them.

## Development builds versus Expo Go

- Expo Go runs only the native modules it already includes. It is fine for JavaScript-only work and quick checks.
- Any library with custom native code, or any config plugin change, needs a development build made with `expo-dev-client` (built through EAS or locally).
- Test the release-like build before release: Expo Go hides differences in permissions, icons, splash behavior and native module setup.

## EAS Build and EAS Update

- Define profiles in `eas.json`: at least `development` (dev client), `preview` (internal test) and `production`. Keep their differences explicit.
- Build with `eas build --profile <name>`; submit with `eas submit` only when the user asks.
- EAS Update ships JavaScript and asset changes to installed apps without a store release. It only works when the native code is compatible with the runtime version. Change the runtime version or build a new binary when native code changes.
- Publish updates to a named branch that matches a build profile, and check which branch a build reads before publishing.

## Environment variables and secrets

- Variables prefixed `EXPO_PUBLIC_` are embedded in the JavaScript bundle. Treat them as public. Never put an API secret there.
- Secrets for server calls belong on a server or in a backend function. For build-time values, use EAS environment variables and EAS secrets.
- Keep local `.env` files out of version control; commit an example file with names and no values.

## Permissions

- Request a permission at the moment the feature needs it, with a short reason shown first. Do not request every permission on launch.
- Handle denial and "never ask again" states with a path to system settings and a working fallback.
- Declare permission strings in config so the store review and the built app match the code.

## Native module decisions

1. Use an Expo SDK module if one covers the need.
2. Otherwise use a well-maintained community library that has a config plugin and supports the React Native version in use.
3. Write a small local module or config plugin only when neither exists, and keep its surface small.
4. Before adopting any module, check its last release, its platform support, its New Architecture status and its license.

## Debugging

1. Read the first error in the terminal or the device log, not the last one.
2. Clear caches with `npx expo start --clear` when the bundle looks stale.
3. Reproduce in a development build before blaming Expo Go or the library.
4. Compare the installed SDK, native dependency versions and runtime version when a build works and an update does not.
5. Use the React Native debugging tools available for the SDK version (the in-app developer menu and the DevTools it links) to inspect state and network.

## Checklist

- SDK version and package versions are compatible (`expo-doctor` is clean).
- Routes, layouts and deep links are tested on a device.
- Native changes are expressed as config plugins.
- Dev, preview and production profiles exist and are documented.
- EXPO_PUBLIC variables contain no secrets.
- Each permission is requested in context with a denial path.
- Updates are published only when the native runtime is unchanged.

## Common pitfalls

- Editing generated native folders by hand, then losing the change on the next prebuild.
- Shipping an EAS Update that calls a native API absent from the installed binary.
- Assuming Expo Go supports a module that needs a development build.
- Putting an API secret in an `EXPO_PUBLIC_` variable.
- Installing Expo-managed packages with plain npm and getting incompatible versions.

## Output format

When reporting a change, list: the SDK version, the files changed, any native change and its config plugin, the build profile used, and what was tested on a device or in which build type.
