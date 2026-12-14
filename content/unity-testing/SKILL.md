---
name: unity-testing
description: >
  Test Unity code with the Unity Test Framework: Edit Mode versus Play Mode tests, test assembly definitions, UnityTest coroutines, mocking strategies, CI runs in batchmode, deterministic tests, and testing ScriptableObjects and serialization.
  Use when asked to add or fix unit tests or integration tests in a Unity project, set up a test asmdef, run tests in CI, make a Unity test deterministic, or check that ScriptableObject data and serialized references are valid.
---

# Unity testing

Unity tests come in two kinds. Edit Mode tests run in the editor without entering Play Mode, and suit plain C# rules and asset checks. Play Mode tests run the game loop and suit behaviour that depends on frames, physics or MonoBehaviour lifecycle. Keep as much logic as possible in the first kind: it is faster and easier to keep deterministic.

## When to use

- Adding tests for a rule, a formula or a data structure.
- Testing a MonoBehaviour over several frames.
- Setting up test assemblies or running tests in continuous integration.

## Core principles

1. Test plain C# first. Move rules out of MonoBehaviours so Edit Mode tests can run them.
2. Keep test code in its own assembly, so it is excluded from player builds.
3. Make tests deterministic: no wall-clock time, no unseeded randomness, no dependence on test order.

## Test assembly definitions

Put tests in folders such as `Tests/EditMode` and `Tests/PlayMode`, each with its own asmdef. The standard setup for an EditMode asmdef:

```json
{
  "name": "Game.Tests.EditMode",
  "references": [ "Game.Core" ],
  "includePlatforms": [ "Editor" ],
  "overrideReferences": true,
  "precompiledReferences": [ "nunit.framework.dll" ],
  "defineConstraints": [ "UNITY_INCLUDE_TESTS" ],
  "autoReferenced": false
}
```

## Edit Mode test

```csharp
using NUnit.Framework;

public class DamageCalculatorTests
{
    [Test]
    public void Armor_reduces_damage_but_never_below_zero()
    {
        var calc = new DamageCalculator();

        Assert.That(calc.Apply(damage: 10, armor: 4), Is.EqualTo(6));
        Assert.That(calc.Apply(damage: 3, armor: 9), Is.EqualTo(0));
    }
}
```

## Play Mode test with UnityTest

```csharp
using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;

public class SpawnerPlayModeTests
{
    private GameObject root;

    [TearDown]
    public void TearDown()
    {
        if (root != null) Object.Destroy(root);
    }

    [UnityTest]
    public IEnumerator Spawner_creates_one_enemy_after_one_frame()
    {
        root = new GameObject("spawner");
        root.AddComponent<Spawner>();

        yield return null; // let Awake and Start run

        var enemies = Object.FindObjectsByType<Enemy>(FindObjectsSortMode.None);
        Assert.That(enemies.Length, Is.EqualTo(1));
    }
}
```

- Yield `null` to advance one frame; prefer waiting for a condition with a timeout.
- Destroy every object you create; a leak can fail the next test.

## Mocking strategies

- Put an interface around engine services that tests need to replace: time, input, random numbers, file access, scene loading.
- Write small hand-made fakes first. A mocking library is fine for interfaces, not for `UnityEngine.Object` types.

## Determinism

- Inject a seeded random source (`new System.Random(seed)`) instead of `UnityEngine.Random` in logic under test. Seed `UnityEngine.Random` explicitly if you must use it.
- Pass time as a parameter, or use a fake clock, so `Time.time` does not vary between runs.
- For physics checks, control the step with `Physics.Simulate(step)` when auto-simulation is off, and compare against a known tolerance.
- Reset static state in `[SetUp]`, so tests do not share it.

## Testing ScriptableObjects and serialization

```csharp
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

public class WeaponAssetTests
{
    [Test]
    public void Every_weapon_asset_has_a_name_and_positive_damage()
    {
        string[] guids = AssetDatabase.FindAssets("t:WeaponData");
        Assert.That(guids, Is.Not.Empty);

        foreach (string guid in guids)
        {
            var weapon = AssetDatabase.LoadAssetAtPath<WeaponData>(AssetDatabase.GUIDToAssetPath(guid));
            Assert.That(weapon.displayName, Is.Not.Empty, weapon.name);
            Assert.That(weapon.damage, Is.GreaterThan(0f), weapon.name);
        }
    }
}
```


## Continuous integration in batchmode

Run tests from the command line with the same Unity version as the project:

```bash
Unity -batchmode -nographics -projectPath "$PROJECT_DIR" \
  -runTests -testPlatform EditMode \
  -testResults "$RESULTS_DIR/editmode.xml" \
  -logFile "$RESULTS_DIR/editmode.log"
```

- Run EditMode and PlayMode as separate jobs. Read the results XML for failures; do not rely on the exit code alone.
- Add `-quit` if the run does not exit on its own; confirm flags for your Unity version.

## Common pitfalls

- Putting test code in a runtime assembly.
- Asserting on frame timing with fixed delays that flake under load.
- Tests that pass alone and fail together because of shared static state.
- Trusting the batchmode exit code without reading the results file.
