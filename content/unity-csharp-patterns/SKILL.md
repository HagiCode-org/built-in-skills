---
name: unity-csharp-patterns
description: >
  Write idiomatic C# for Unity: MonoBehaviour lifecycle order, ScriptableObject data, coroutines versus async Awaitable, C# events, object pooling, [SerializeField] serialization and destroyed-object null checks.
  Use when writing or reviewing Unity C# scripts, fixing a "missing reference" or "destroyed object" bug, choosing between Update, coroutines and async, or asking about Awake versus Start, OnEnable, ScriptableObject, SerializeField, ObjectPool or GetComponent in Update.
---

# Unity C# patterns

Unity code is C#, but the engine calls your methods in a fixed order and treats its own objects differently from plain .NET objects. Most Unity bugs come from ignoring one of those two facts. This skill gives the habits that avoid them.

## When to use

- Writing a MonoBehaviour, a ScriptableObject or a plain C# class used by Unity code.
- Reviewing a script for lifecycle, allocation or serialization problems.
- Fixing null reference errors or "destroyed object" errors.
- Choosing between Update, coroutines, async code and events.

## Core principles

1. Check the Unity version first (`ProjectSettings/ProjectVersion.txt`). APIs such as `FindFirstObjectByType` and `Awaitable` only exist in newer releases. Confirm any API against the manual for that exact version.
2. Keep engine calls at the edges. Rules that do not need `UnityEngine` belong in plain C# classes that tests can run without a scene.
3. Look things up once. Anything in `Update` or `FixedUpdate` runs every frame.
4. Serialize on purpose. Unity saves data fields, not behaviour.

## Lifecycle order

For one object on its first activation:

`Awake` -> `OnEnable` -> `Start` (before the first frame the script is enabled) -> `FixedUpdate` (zero or more, on the fixed step) -> `Update` -> `LateUpdate` -> ... -> `OnDisable` -> `OnDestroy`

- `Awake`: set up your own references. It runs once, when the object loads while active.
- `OnEnable` and `OnDisable` run every time the component or its GameObject is enabled or disabled. Subscribe and unsubscribe to events there.
- `Start` runs only while the component is enabled. Use it when you need other objects to have finished `Awake`.

```csharp
using UnityEngine;

public class Turret : MonoBehaviour
{
    [SerializeField] private float range = 10f;
    [SerializeField] private Transform muzzle;

    private Rigidbody body;

    private void Awake()
    {
        body = GetComponent<Rigidbody>(); // cache once, never per frame
    }

    private void OnEnable() => GameEvents.EnemySpawned += OnEnemySpawned;
    private void OnDisable() => GameEvents.EnemySpawned -= OnEnemySpawned;

    private void OnEnemySpawned(Health enemy) { /* ... */ }
}
```

## Serialization

- `[SerializeField] private` keeps a field private and editable in the Inspector. Prefer it over `public` fields.
- Properties, static fields, `Dictionary<,>` and fields marked `[NonSerialized]` are not saved. Lists and arrays of serializable types are.
- Renaming a serialized field silently resets its saved value. Add `[FormerlySerializedAs("oldName")]` when you rename.

## Destroyed objects and null

- `Destroy(obj)` takes effect at the end of the frame, so the reference is still set for a moment.
- `UnityEngine.Object` overloads `==`, so `obj == null` is true for a destroyed object. The `?.` and `??` operators ignore that overload: `obj?.Method()` can run on a destroyed object. Write `if (obj != null)` instead.
- Plain C# objects have no such overload; a normal null check is correct for them.

## ScriptableObject data

```csharp
using UnityEngine;

[CreateAssetMenu(menuName = "Game/Weapon Data")]
public class WeaponData : ScriptableObject
{
    public string displayName;
    [Min(0f)] public float damage = 5f;
    public float cooldownSeconds = 0.5f;
}
```

- Use ScriptableObjects for shared configuration, balance tables and event channels.
- Do not write runtime state into the asset. Changes made to an asset during Play Mode in the editor are not reverted when Play Mode stops, and a saved change can ship by accident. Keep runtime state in a plain class or component, or in an instance created with `Instantiate(data)`.

## Asynchronous work

- Coroutines: `StartCoroutine`, `yield return null`, `yield return new WaitForSeconds(t)`. A `WaitForSeconds` allocates when created, so cache it when it is reused. A coroutine stops when its GameObject is destroyed or disabled, and `StartCoroutine` fails on an inactive GameObject.
- `Awaitable` (Unity 2023.1 and later, check your version) is the built-in async type. Pass `destroyCancellationToken` so work stops when the object is destroyed.
- Do not use `Task.Delay` for frame timing. It runs on wall-clock time and not on Unity's frame loop.
- A third-party library such as UniTask is an option only if the project already uses it.

## Events and decoupling

- Use C# `event` or `Action<T>` for code-to-code notifications. Unsubscribe in `OnDisable` or `OnDestroy`, or the handler keeps calling a destroyed object.
- Use `UnityEvent` when a designer must wire callbacks in the Inspector. It is slower than a C# delegate, so keep it for UI and rare callbacks.

## Object pooling

```csharp
using UnityEngine;
using UnityEngine.Pool;

public class BulletSpawner : MonoBehaviour
{
    [SerializeField] private Bullet bulletPrefab;
    private ObjectPool<Bullet> pool;

    private void Awake()
    {
        pool = new ObjectPool<Bullet>(
            createFunc: () => Instantiate(bulletPrefab),
            actionOnGet: b => b.gameObject.SetActive(true),
            actionOnRelease: b => b.gameObject.SetActive(false),
            actionOnDestroy: b => Destroy(b.gameObject),
            defaultCapacity: 64,
            maxSize: 256);
    }

    public Bullet Fire() => pool.Get();
}
```

The pooled object must reset its own state in `actionOnGet` and call `pool.Release(this)` when it is done.

## Workflow

1. Read the Unity version and render pipeline.
2. Split the work: ScriptableObject for config, component for behaviour, plain class for rules.
3. Declare `[SerializeField] private` fields; cache references in `Awake`.
4. Subscribe in `OnEnable`, unsubscribe in `OnDisable`.
5. Make per-frame code cheap: no lookup, no allocation, no LINQ.
6. Run in Play Mode and check the Console for errors and warnings.

## Checklist

- [ ] No `GetComponent`, `Find*` or `SendMessage` in `Update`, `FixedUpdate` or `LateUpdate`.
- [ ] Tags compared with `CompareTag`, not `==` on strings.
- [ ] No `?.` or `??` on Unity objects.
- [ ] Every event subscription has a matching unsubscription.
- [ ] Renamed serialized fields have `[FormerlySerializedAs]`.

## Common pitfalls

- Assuming `Start` of object A runs before `Awake` of object B.
- Relying on `Destroy` to remove an object immediately.
- Calling `Instantiate` in a loop with no pool.
- Editing a ScriptableObject asset at runtime.
- Using `public` fields only to make them visible in the Inspector. Use `[SerializeField] private` instead.
