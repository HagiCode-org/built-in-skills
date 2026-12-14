---
name: bepinex-plugin
description: >
  Build a BepInEx plugin for a Unity game: plugin class and metadata attributes, config entries, logging, dependencies
  and incompatibilities, lifecycle, target framework choice, build output and in-game testing. Use when creating or
  changing a BepInEx mod, choosing netstandard2.1 or net35/net472, binding a config option, declaring a dependency on
  another plugin, or when a plugin does not load. Trigger phrases: BepInEx, BaseUnityPlugin, BepInPlugin, plugin GUID,
  ConfigEntry, LogOutput.log, Chainloader.
---

# BepInEx plugin

BepInEx is a loader that loads plugins (.NET assemblies) into a Unity game running on Mono. A plugin is a class that
derives from `BaseUnityPlugin`, carries a metadata attribute and is loaded from `BepInEx/plugins/`. This skill covers
the plugin itself. Patching is in `harmony-patching`; runtime rules are in `unity-mod-runtime-rules`.

## When to use

- Starting a new BepInEx mod for a Unity game, or changing an existing one.
- Adding a user-facing setting, a log message policy or a dependency on another plugin.
- A plugin is not loading, loads twice, or conflicts with another plugin.

## Core principles

- **Confirm the loader and its version first.** BepInEx 5 (Mono) and BepInEx 6 (for newer and IL2CPP builds) have
  different plugin base classes and APIs. Read the docs of the version the game uses; the examples below are BepInEx 5.
- **Match the target framework to the game's runtime.** Unity's Mono runtime versions differ. Use the target that the
  loader's own template or the game's existing plugins use (commonly `netstandard2.1` for newer Mono builds and
  `net35` or `net472` for older ones). Do not guess; check the template and reference the game's assemblies that match.
- **The GUID is the identity.** Use a reverse-domain string that never changes. Other plugins depend on it, and so do
  user configs and saved state.
- **Reference game and Unity assemblies with `Private=false`.** They come from the game's managed folder and are never
  copied into the output.
- **Keep `Awake` light.** Bind config, create the Harmony instance and register events. Do not scan the scene here.

## Plugin skeleton (BepInEx 5)

```csharp
using BepInEx;
using BepInEx.Configuration;
using BepInEx.Logging;
using HarmonyLib;

[BepInPlugin(PluginGuid, PluginName, PluginVersion)]
[BepInDependency("com.example.libmod", BepInDependency.DependencyFlags.HardDependency)]
[BepInIncompatibility("com.example.oldmod")]
public class Plugin : BaseUnityPlugin
{
    public const string PluginGuid = "com.example.mymod";
    public const string PluginName = "My Mod";
    public const string PluginVersion = "1.0.0";

    internal static ManualLogSource Log;
    internal static ConfigEntry<bool> EnableFeature;
    private Harmony _harmony;

    private void Awake()
    {
        Log = Logger;                       // ManualLogSource of this plugin
        EnableFeature = Config.Bind("General", "EnableFeature", true,
            "Turn the feature on or off.");

        _harmony = new Harmony(PluginGuid);
        _harmony.PatchAll();
        Log.LogInfo($"{PluginName} {PluginVersion} loaded.");
    }

    private void OnDestroy()
    {
        _harmony?.UnpatchSelf();
    }
}
```

## Configuration

- `Config.Bind(section, key, default, description)` returns a `ConfigEntry<T>`. The value is written to the
  `BepInEx/config/<GUID>.cfg` file the first time and read back afterwards.
- Keep names stable. Renaming a section or key resets the user's value to the default.
- Read `EnableFeature.Value` where the behaviour is used, not once into a static copy, if the user may change it at
  runtime. Subscribe to `EnableFeature.SettingChanged` when the change needs work done.
- Limit the number of settings. Each one is a support question.

## Logging

- `Logger` (a `ManualLogSource`) writes to the BepInEx console and `BepInEx/LogOutput.log`.
- Use `LogInfo` for state changes, `LogWarning` for recoverable problems, `LogError` for failures that disable a
  feature. Put the plugin name in messages when several plugins share the log.
- Log a missing target or a missing dependency once at startup, then stay quiet. Do not log per frame.

## Dependencies and incompatibilities

- `[BepInDependency(guid, HardDependency)]`: BepInEx refuses to load this plugin if the other is missing, and loads
  the other one first. Use it for a library you cannot work without.
- `[BepInDependency(guid, SoftDependency)]`: only orders the load; the plugin still loads without the other one. Check
  at runtime whether it is present (see `mod-compat-and-dependencies`).
- `[BepInIncompatibility(guid)]`: BepInEx refuses to load both plugins together. Use it only when the conflict is real
  and tested.

## Lifecycle

1. BepInEx finds the assembly, reads the attributes and creates the plugin instance.
2. `Awake` runs once. Bind config and apply patches here.
3. Game scene and object lifecycle callbacks run on the plugin's own `MonoBehaviour` (`Update`, `OnDestroy`).
4. `OnDestroy` runs when the plugin object is destroyed (usually at game exit). Undo patches and events here.

## Build and output

- Build in Release. The output DLL must sit in a folder under `BepInEx/plugins/`; the other files the plugin ships
  (assets, a readme) go beside it in the same folder.
- Do not copy `BepInEx.dll`, `0Harmony.dll`, `UnityEngine*.dll` or `Assembly-CSharp.dll` into the plugin folder unless
  the loader's own packaging rules say the shared library must ship. The game and the loader already provide them.
- A post-build copy into the game folder is convenient for testing; keep it opt-in so a normal build never touches an
  install.

## Testing in the game

1. Start the game once with the plugin installed. Read `LogOutput.log` for the GUID, the version and any load error.
2. Confirm the plugin appears in the loader's plugin list (the log shows it at startup).
3. Test one feature at a time. Toggle the config value and confirm the behaviour changes without a restart, if you
   claim that.
4. Test with and without each declared dependency and with the game's save reset to a known state.
5. Record the game version, the BepInEx version and the plugin version used in the test.

## Pitfalls

- Using a changing GUID or a GUID with spaces. Keep it constant and lowercase by convention.
- Forgetting `PatchAll` or calling it on the wrong assembly, so nothing is patched.
- Keeping a reference to a Unity object in a static field across scenes.
- Building against one Unity version and running on another. Match the game's managed assemblies.
- Shipping the game's DLLs with the plugin, which breaks on the next game update.
- Relying on `Config.Bind` defaults for values the player should choose consciously (a risky option should default off).

## Checklist

- [ ] Loader and version confirmed; plugin base class matches it.
- [ ] Target framework matches the game's runtime; game assemblies use `Private=false`.
- [ ] GUID, name and version are constant and in the metadata attribute.
- [ ] Dependencies are hard or soft as intended; incompatibilities are real and tested.
- [ ] Config keys are stable and documented in the readme.
- [ ] `OnDestroy` (or the disable path) reverts patches and events.
- [ ] Load verified in `LogOutput.log` on the target game build.
