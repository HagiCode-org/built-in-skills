---
name: unity-architecture
description: >
  Plan Unity project and scene architecture: scenes versus prefabs, prefab variants and overrides, additive scene loading, Addressables basics, assembly definitions, dependency direction, data-driven design, service access without singleton abuse and folder layout.
  Use when starting or restructuring a Unity project, splitting a large scene, adding .asmdef files, deciding how systems reference each other, adopting Addressables, or asked about prefab variants, additive loading, Assets folder layout or why a singleton causes trouble.
---

# Unity architecture

Architecture in Unity is mostly about four things: what lives in a scene and what lives in a prefab, how content is loaded, how code is split into compile units, and how systems find each other. Decide these early. Restructuring them later means moving assets and GUIDs, which is slow and risky.

## When to use

- Starting a project or adding a new feature area.
- A scene has grown past what one person can edit without conflicts, or compile times are high.
- Choosing between prefabs, prefab variants, additive scenes and Addressables.

## Core principles

1. Check the Unity version and the render pipeline first. Addressables, asmdef behaviour and prefab tooling vary by release.
2. Prefabs hold reusable content. Scenes hold the arrangement of that content. Put logic in components and data in ScriptableObjects, not in scene-only setup.
3. Dependencies point one way: game features depend on core, core depends on nothing game-specific.

## Scenes and prefabs

- A prefab is the source for every instance. Change the prefab, and all instances follow, except where an instance has an override.
- Prefab variants inherit from a base prefab. Use them for a "same thing, different numbers or look" case, such as an enemy tier.
- Keep nested prefabs shallow: deep nesting makes overrides hard to trace. Use "Apply" only when a change belongs to every instance.
- Do not put shared managers in each scene. Use a small bootstrap scene that loads once, then loads content additively.

## Additive scene loading

```csharp
using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;

public class LevelLoader : MonoBehaviour
{
    public IEnumerator LoadLevel(string sceneName)
    {
        var op = SceneManager.LoadSceneAsync(sceneName, LoadSceneMode.Additive);
        yield return op;
        SceneManager.SetActiveScene(SceneManager.GetSceneByName(sceneName));
    }

    public IEnumerator UnloadLevel(string sceneName)
    {
        yield return SceneManager.UnloadSceneAsync(sceneName);
    }
}
```

## Addressables basics

- Addressables loads content by address or `AssetReference`, from groups that you define in the Addressables Groups window. Use it for content that is large, downloaded later or versioned separately.
- Every asynchronous load returns a handle. Release it when the content is no longer used, or memory is never freed.

```csharp
using System.Collections;
using UnityEngine;
using UnityEngine.AddressableAssets;
using UnityEngine.ResourceManagement.AsyncOperations;

public class EnemySpawner : MonoBehaviour
{
    [SerializeField] private AssetReferenceGameObject enemyRef;
    private GameObject instance;

    private IEnumerator Start()
    {
        var handle = enemyRef.InstantiateAsync(transform.position, Quaternion.identity);
        yield return handle;
        if (handle.Status == AsyncOperationStatus.Succeeded)
            instance = handle.Result;
    }

    private void OnDestroy()
    {
        if (instance != null)
            Addressables.ReleaseInstance(instance);
    }
}
```

## Assembly definitions

- An `.asmdef` file turns its folder into a compile unit. Code outside it that uses it must reference it by name or by GUID.
- Keep the dependency graph acyclic. If two asmdefs need each other, extract the shared types into a third one.
- Set `noEngineReferences: true` on a core assembly that should not touch `UnityEngine`. The compiler then enforces the boundary.
- Editor-only code goes in an asmdef with `"includePlatforms": ["Editor"]`, or in an `Editor` folder with no asmdef in a project that does not use asmdefs.

## Dependency direction

- Core rules (damage formulas, inventory logic, save format) depend on nothing else in the game.
- Gameplay depends on core. UI depends on gameplay through read-only views or events. Gameplay does not call UI classes directly.

## Data-driven design

- Balance numbers and level settings live in ScriptableObjects that designers can edit; code reads them and does not hard-code them.
- Give every data asset a stable ID. Asset names change; IDs used in save files should not.

## Service access without singleton abuse

A static singleton is the quickest way to reach a system, and the quickest way to create hidden coupling, load-order bugs and state that leaks between scenes and tests. Prefer:

```csharp
// Composition root: one bootstrap component creates plain C# services and hands them out.
using UnityEngine;

public class GameBootstrap : MonoBehaviour
{
    [SerializeField] private SaveConfig saveConfig;   // ScriptableObject
    [SerializeField] private HudView hud;             // scene reference

    private void Awake()
    {
        var save = new SaveService(saveConfig.folderName);
        hud.Bind(new HudPresenter(save));
    }
}
```

Other options: explicit serialized references in the Inspector, a DI container that the project already uses (for example VContainer or Zenject), or a small event channel ScriptableObject. If you must use a static accessor, keep it read-only, and clear its state when a scene or domain reload starts.

## Folder layout

A common layout, adjusted to the project:

```
Assets/
  _Project/          own code and content
    Core/            asmdef, no engine references
    Gameplay/
    UI/
    Editor/          editor-only code
    Content/         prefabs, scenes, ScriptableObject data
  Plugins/           third-party code, kept as delivered
  Tests/             EditMode and PlayMode test asmdefs
```

Move assets only inside the Unity Editor, never with a file manager, because the `.meta` GUIDs are lost.

## Common pitfalls

- Moving assets outside the editor, which breaks references.
- One scene that holds every level and every manager.
- Loading an additive scene and never unloading it.
- A static singleton that the tests cannot reset.
