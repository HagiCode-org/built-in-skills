---
name: mod-compat-and-dependencies
description: >
  Manage compatibility between a mod, other mods and game versions: declare required mods, set load order, detect
  soft dependencies and conflicts at runtime, prefer feature detection over version checks, triage breakage after a
  game update, write deprecation and migration notes, and tell users clearly what conflicts. Use when a mod needs
  another mod, when two mods patch the same thing, when a game update breaks a mod, or when writing a compatibility
  statement. Trigger phrases: mod dependency, load order, conflict, incompatible, game update broke, soft dependency,
  feature detection, migration, deprecated.
---

# Mod compatibility and dependencies

Mods rarely break alone. They break when the game changes under them, when a required mod is missing, or when two
mods change the same behaviour. This skill sets the rules for declaring what a mod needs, detecting it at runtime,
and explaining failures to players.

## When to use

- A mod needs a library or another mod, or might optionally use one.
- Two mods patch the same method or change the same data.
- A game update broke a mod and you need to find out why.
- You are writing the compatibility section of a readme or a release note.

## Core principles

- **Declare what you need; detect what you optionally use.** Required mods go in the loader or site metadata. Optional
  mods are checked at runtime.
- **Feature detection beats version checks.** Test whether the method, field or type exists and has the expected
  shape. A version number says what was true at release; the member says what is true now.
- **Load order is a promise, not a guess.** Declare it with the loader's dependency attributes or patch-order
  attributes instead of relying on alphabetical or file order.
- **Fail closed and say why.** When a required part is missing, disable the feature and log one clear line that names
  the missing mod and the version needed.
- **Never hide a conflict.** If two mods cannot run together, declare the incompatibility and tell the user.

## Declaring dependencies

- Loader-level (BepInEx 5 example): `[BepInDependency("com.example.lib", BepInDependency.DependencyFlags.HardDependency)]`
  for a required plugin, `SoftDependency` for an optional one that only sets the order, and
  `[BepInIncompatibility("com.example.other")]` only for a tested conflict.
- Site-level: Thunderstore and similar sites read a dependency list in the manifest. Keep it equal to the loader-level
  declaration.
- Platform-level (for example a Steam Workshop "required items" list): keep it in sync with the mod's real needs.
- Patch-level: `[HarmonyBefore]` and `[HarmonyAfter]` order two Harmony patches on the same target.

## Detecting an optional mod at runtime

```csharp
using BepInEx;
using BepInEx.Bootstrap;

static class OptionalLib
{
    public const string Guid = "com.example.lib";
    public const string MinVersion = "1.4.0";

    public static bool TryGetVersion(out System.Version version)
    {
        version = null;
        if (!Chainloader.PluginInfos.TryGetValue(Guid, out var info)) return false;
        version = info.Metadata.Version;
        return version != null && version >= new System.Version(MinVersion);
    }
}
```

- Run the check once at startup or on the event that needs it, and cache the answer.
- If the detected version is older than needed, disable only the feature that needs it and log the requirement.
- Do not reach into another mod's private types with reflection unless you have no public surface. If you must, check
  every member exists before use.

## Feature detection for game changes

```csharp
using System.Reflection;
using HarmonyLib;

static MethodInfo FindRefresh()
{
    var m = AccessTools.Method(typeof(Shop), "Refresh", Type.EmptyTypes);
    if (m == null)
        Plugin.Log.LogWarning("Shop.Refresh not found in this game build; feature disabled.");
    return m;
}
```

- Check that the target exists and the parameter list matches before you patch it.
- Log a missing target once, then skip the patch. A silent skip makes the next bug invisible.
- Keep a single table of game members your mod depends on. After an update, check that table first.

## Triage after a game update

1. Read the loader log from the first error. Note the game version and the loader version.
2. List the members the mod patches or reads (the table above). Check each one against the new build.
3. For a missing member, find the new name or shape before writing code. Do not guess the replacement.
4. Check whether another mod changed the same member in the same update; the conflict may be the cause.
5. Fix in a branch, test the fix on the new build and on the previous one if players still use it.
6. Write the compatibility line: which game version the fix targets and which versions are known to be broken.

## Conflict and migration notes

- Write one line per known conflict: the other mod, what breaks, and the workaround or the setting that avoids it.
- For a deprecated setting or item, keep the old key readable for one release and log a warning when it is used.
- For a save or data format change, write a migration note with the steps and a backup recommendation. Never migrate
  silently in place without a backup path.
- When a feature is removed, say so in the changelog with the replacement, if there is one.

## Pitfalls

- Checking the game version string to decide behaviour. Builds with the same string can differ, and fixed builds
  often keep the version.
- Treating a soft dependency as optional at compile time but assuming it exists at runtime.
- Using a hard dependency for a feature that only a few players use, which forces an install for everyone.
- Declaring an incompatibility from one bad report that was never reproduced.
- Two mods that both call `harmony.PatchAll()` on the same assembly.
- Writing "compatible with everything" in a readme. State the versions and the mods you tested with.

## Checklist

- [ ] Required mods are declared at the loader level and on the site or platform.
- [ ] Optional mods are detected at runtime, and their absence disables only one feature.
- [ ] Load order uses dependency or patch-order attributes, not file order.
- [ ] Game members the mod depends on are listed and checked on each game update.
- [ ] Missing targets log once with a clear message.
- [ ] Every known conflict and migration is written in the readme or changelog.
- [ ] The compatibility line names the tested game and loader versions.
