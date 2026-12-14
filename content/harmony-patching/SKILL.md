---
name: harmony-patching
description: >
  Write, target, order, debug and remove Harmony patches (Prefix, Postfix, Finalizer, Transpiler) in .NET and Mono
  games using Harmony or HarmonyX. Use when a mod must change a game method, read or set private fields, change a
  return value, skip original code, resolve patch conflicts, or fix a patch that silently does nothing. Trigger
  phrases: Harmony, HarmonyX, Prefix, Postfix, Transpiler, PatchAll, __instance, __result, patch conflict, unpatch.
---

# Harmony patching

Harmony rewrites a game method at runtime so your code runs before, after or instead of it. It is the most common
way to change a Unity or Mono game when the game offers no hook. Use it only when no event, data file or official
extension point does the job, and keep every patch small.

## When to use

- The game has no hook, event or data-driven setting for the behaviour you need.
- You need to read or change a private field, a return value or the arguments of a game method.
- You must run code around a method without copying its body.

Before writing a patch, check the game's build and the Harmony version the loader ships. Harmony and HarmonyX differ
in small ways (attribute names, `TargetMethods`, debug flags); read the docs of the version that is actually in use.

## Core principles

- **Patch the smallest surface.** Prefer a Postfix that adjusts a result over a Prefix that replaces the method.
- **Never return `false` from a Prefix unless you own the whole behaviour.** It skips the original and breaks every
  other mod that expects it to run.
- **Target by reference, not by string, when the type is public.** `nameof` survives renames of the member and is
  checked by the compiler. Use string or reflection targets only for internal or generated members, and check them.
- **Each patch states its target and the game build it was verified on,** in a comment next to the class.
- **Patches must not throw.** An exception in a Prefix or Postfix propagates into the game's own code path.
- **Keep one `Harmony` instance per mod, with a unique id** (conventionally a reverse domain such as `com.author.mod`).

## Patch shapes

```csharp
using System;
using HarmonyLib;

// Hypothetical game type. Replace with the real type and check its signature in the game's assemblies.
[HarmonyPatch(typeof(Shop), nameof(Shop.GetPrice))]
static class Shop_GetPrice_Patch
{
    // Runs before. Return false to skip the original (only when you own the behaviour).
    static bool Prefix(Shop __instance, ref int __state)
    {
        __state = Environment.TickCount;   // passed to Postfix through __state
        return true;
    }

    // Runs after. __result is the original return value; ref allows changing it.
    static void Postfix(Shop __instance, ref int __result, int __state)
    {
        __result = Math.Max(0, __result - 5);
    }
}

// Private field access: ___ followed by the field name.
[HarmonyPatch(typeof(Shop), "Refresh")]
static class Shop_Refresh_Patch
{
    static void Postfix(Shop __instance, ref int ___stock)
    {
        // ___stock is the private field "stock" of Shop; ref lets you write it.
    }
}

// Finalizer: runs even when the original threw. Return null to swallow, or the exception to keep it.
[HarmonyPatch(typeof(Shop), "Refresh")]
static class Shop_Refresh_Finalizer
{
    static Exception Finalizer(Exception __exception) =>
        __exception == null ? null : __exception;   // log here if you want to see failures
}
```

Targeting an internal or generated method, when the attribute cannot name it:

```csharp
[HarmonyPatch]
static class Internal_Compute_Patch
{
    static MethodBase TargetMethod() =>
        AccessTools.Method("Game.Internal.Economy:ComputeTax", new[] { typeof(int) });

    static void Postfix(ref int __result) { /* ... */ }
}
```

Transpilers rewrite IL and are the most fragile kind. Use one only when a Prefix or Postfix cannot do it:

```csharp
static IEnumerable<CodeInstruction> Transpiler(IEnumerable<CodeInstruction> instructions)
{
    var from = AccessTools.Method(typeof(Economy), nameof(Economy.Compute));
    var to = AccessTools.Method(typeof(MyPatch), nameof(MyPatch.ComputeReplacement));
    foreach (var ins in instructions)
    {
        if (ins.Calls(from)) ins.operand = to;
        yield return ins;
    }
}
```

## Ordering and priority

- `[HarmonyPriority(Priority.First)]` (or `Priority.High`, `Priority.Last`) orders patches on the same method.
- `[HarmonyBefore("other.mod.id")]` and `[HarmonyAfter("other.mod.id")]` order against another mod's patch id.
- Ordering does not fix two patches that both replace the result; use it so a Postfix sees the other mod's final value.

## Applying and removing

```csharp
var harmony = new Harmony("com.example.mymod");
harmony.PatchAll(typeof(Plugin).Assembly);   // applies every [HarmonyPatch] class in the assembly
// ...
harmony.UnpatchSelf();                       // removes everything this instance applied
```

- Apply patches once. Applying the same patches twice doubles their effect.
- Remove them when the mod is disabled or unloaded, so a disabled mod does not keep changing the game.
- Keep the `Harmony` instance in a field so the unpatch path can reach it.
- Use `AccessTools` to look up members (`Method`, `Field`, `Property`, `TypeByName`) and check for `null` before patching.

## Debugging a patch that does nothing

1. Check the loader log for a patch error or a warning about the target.
2. Confirm the target: the name, the parameter types and the declaring type exist in the game build in use.
3. Add a temporary log line at the top of the Prefix. If it never prints, the target is wrong or the method never runs.
4. Check that `PatchAll` ran for the right assembly (the one that holds the patch classes).
5. Look for a conflicting patch from another mod that returns `false` from a Prefix.
6. Enable Harmony's debug output only while investigating, and turn it off before release.

## Pitfalls

- A Prefix returning `false` silently disables the method for every mod.
- A Postfix that writes `__result` on a `void` method does not compile; check the signature.
- Overloads and generic methods need explicit parameter types or a `TargetMethods` implementation.
- A game update can rename or inline the target. Re-verify every patch after an update, and fail loudly when a target
  is missing. Patches on per-frame methods must not allocate, log or search the scene.

## Checklist

- [ ] The patch is needed: no event, hook or data setting exists (checked and recorded).
- [ ] Target, signature and game build are written in a comment.
- [ ] Prefix returns `true` unless the behaviour is fully replaced on purpose.
- [ ] Exceptions are caught and logged; nothing propagates into game code.
- [ ] Patch ids are unique; `UnpatchSelf` runs on disable or unload.
- [ ] Missing targets are logged once, not thrown every frame.
