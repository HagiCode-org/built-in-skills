---
name: unity-mod-runtime-rules
description: >
  Rules for code that runs inside a running Unity game as a mod: main-thread-only Unity API, static initialization,
  singletons, symmetric enable and disable with cleanup, coroutine ownership, scene load events, per-frame cost,
  DontDestroyOnLoad, safe reflection, exception isolation and logging. Use when writing or reviewing any mod code that
  touches GameObjects, MonoBehaviours, scenes, coroutines or game singletons, or when a mod crashes, leaks, or breaks
  after a scene change or a re-enable. Trigger phrases: Unity main thread, MonoBehaviour, coroutine, sceneLoaded,
  DontDestroyOnLoad, singleton, OnDisable, mod crash, memory leak.
---

# Unity mod runtime rules

A mod shares one process, one main thread and one set of static fields with the game. These rules keep a mod from
crashing the game, leaking objects, or breaking when a scene changes or the mod is turned off and on again.

## When to use

- Writing or reviewing any code that runs inside the game process after startup.
- A mod works the first time but fails after a scene change, a save load, a re-enable or a window resize.
- A mod logs errors every frame, slows the game, or leaves objects behind when disabled.

Check the game's Unity version before relying on any API. Behaviour of coroutines, scene events and the destroyed-object
check is stable across versions, but newer APIs (for example, asynchronous scene operations) differ; read the docs for
the version you target.

## Core principles

- **Unity API only on the main thread.** Object creation, `Find*`, `AddComponent`, `Destroy`, `Time`, `Application` and
  game singletons must run there. Move results from worker threads back before touching them.
- **Static state outlives a disabled mod.** Every static reference, event subscription and created object needs an
  owner that releases it when the mod is disabled.
- **Enable and disable are a pair.** Whatever `OnEnable` or `Install` attaches, `OnDisable` or `Uninstall` detaches.
- **Isolate failures.** Catch exceptions at the mod's entry points (patch bodies, event handlers, update loops) and log
  them. A mod error should cost one feature, not the game.
- **Do less per frame.** Cache lookups, set up work on events, and throttle anything that scans the scene.

## Threads and static state

```csharp
// Wrong: static field initializer touches Unity. A failure here poisons the type for the whole session.
static GameObject Root = new GameObject("MyMod");

// Right: create on first use on the main thread, and recreate it if Unity destroyed it.
static GameObject _root;
static GameObject Root
{
    get
    {
        if (_root == null) _root = new GameObject("MyMod") { hideFlags = HideFlags.HideAndDontSave };
        return _root;
    }
}
```

- Use `== null` for Unity objects. A destroyed object is "null" under Unity's operator but not under `is null` or `??`.
- Do not depend on static constructors having run at a convenient time; the first access decides.
- Game singletons may create themselves on first access. Check whether the game offers a "has instance" query and
  wait for a clear "ready" signal (a loaded flag) instead of assuming the object is fully populated.

## Lifecycle, subscriptions and cleanup

```csharp
using UnityEngine;
using UnityEngine.SceneManagement;

public class SceneWatcher : MonoBehaviour
{
    private void OnEnable()  => SceneManager.sceneLoaded += OnSceneLoaded;
    private void OnDisable() => SceneManager.sceneLoaded -= OnSceneLoaded;

    private static void OnSceneLoaded(Scene scene, LoadSceneMode mode) { /* react to the new scene */ }
}
```

- Every `+=` has a matching `-=` in the same place, or in one tracked list that is cleared on disable.
- Patches and events registered in `Awake` or `Install` are removed on the disable path, not only at quit.
- Cleanup must not throw. A mod that is disabled and enabled again must behave as if freshly loaded; test that cycle.

## Coroutines

- A coroutine belongs to the `MonoBehaviour` that started it. Keep the handle and stop it explicitly.
- Disabling the component does not stop a coroutine that is already running. Stop it in `OnDisable`.
- Destroying or deactivating the owning GameObject stops its coroutines. Do not start coroutines on a GameObject that
  the game may destroy and expect them to survive.
- Use `yield return null` for per-frame loops only when they are needed. Prefer events or a timer with a long interval.

```csharp
private Coroutine _poll;
private void OnEnable()  => _poll = StartCoroutine(PollLoop());
private void OnDisable()
{
    if (_poll != null) StopCoroutine(_poll);
    _poll = null;
}
private System.Collections.IEnumerator PollLoop()
{
    var wait = new WaitForSeconds(2f);   // allocated once, not per iteration
    while (true)
    {
        Refresh();
        yield return wait;
    }
}
```

## Scene changes and persistence

- Treat every scene change as destroying the objects the mod found in the previous scene. Look them up again, and
  drop references to the old ones.
- Use `DontDestroyOnLoad` only for an object the mod owns and that must survive a scene change. Do not use it to keep
  game objects alive. Make sure only one such object exists (check before creating).
- Use a "scene loaded" event or the game's own scene hook instead of polling `GameObject.Find` every frame.

## Per-frame cost

- `Update`, `LateUpdate` and `OnGUI` run every frame. Do no allocation, string building, logging or scene searches
  there.
- Cache `Find`, `GetComponent` and reflection results. Invalidate the cache on scene change or on the event that makes
  it stale.
- Throttle periodic work with a time check (`Time.unscaledTime`) and skip it while the game is paused if it is not
  needed then.

## Reflection and IL2CPP

- Look up members once and check for `null`. Keep field and method names in one class so a game update breaks in one
  place and the log names it.
- Avoid runtime code generation (`System.Reflection.Emit`, `Expression.Compile`) in new code; it does not work on the
  IL2CPP backend. If the game can use IL2CPP, prefer plain code and attribute-based patches.

## Exception isolation and logging

- Catch at each entry point and log an unexpected failure once with its context, then let the game continue.
  Repeating the same error every frame fills the log and hides the real problem.
- Use the loader's logger, not `Debug.Log`, unless the loader's docs say otherwise.
- Never swallow exceptions silently; an empty `catch` hides why a feature stopped.

## Pitfalls

- Creating a `GameObject` from a worker thread, or from a static initializer during game startup.
- Forgetting to unsubscribe from `sceneLoaded` or from a game event, so a disabled mod still runs.
- Using `??` or `is null` on a Unity object that was destroyed, which then throws later.
- Starting a coroutine on an inactive GameObject, where it silently never runs.
- Holding a reference to a scene object across a scene change.
- A `Time.deltaTime` based timer that behaves differently when the game is paused.

## Checklist

- [ ] Unity API calls happen only on the main thread.
- [ ] No Unity object is created or touched in a static initializer.
- [ ] Every subscription, patch and coroutine has a removal in the disable path.
- [ ] Entry points catch and log exceptions once.
- [ ] No per-frame allocation, logging or scene search in hot paths.
- [ ] Enable, disable, scene change and re-enable were all tested in the game.
