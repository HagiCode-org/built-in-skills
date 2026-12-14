---
name: unity-editor-tooling
description: >
  Build Unity editor extensions: custom Inspectors, PropertyDrawers, EditorWindow, menu items, Gizmos, SerializedObject and undo, AssetPostprocessor, build pre and post hooks, and keeping editor code out of player builds with Editor folders and asmdefs.
  Use when asked to write an editor script, a custom Inspector, a property drawer, an editor window or menu command, import rules, a build validation step, or when editor code breaks a player build.
---

# Unity editor tooling

Editor tools make designers and programmers faster, and they run inside the Unity Editor, not in the game. The main risks are editor code leaking into player builds, edits that do not save or undo, and import scripts that change assets on every import. This skill covers the patterns that avoid those risks.

## When to use

- A designer needs a clearer Inspector for a component or ScriptableObject.
- A repeated manual setup step should become a menu command or window.
- Import settings must follow a folder rule automatically.
- A build must fail when content is wrong.

## Core principles

1. Editor code never ships. Keep it in an `Editor` folder or an Editor-only asmdef.
2. Edit through `SerializedObject` and the undo system, so changes are saved, undoable and visible in prefab overrides.
3. Make asset post-processing idempotent and limited to its rule.

## Where editor code lives

- A folder named `Editor` anywhere under `Assets` is compiled into the Editor assembly and is excluded from player builds.
- An asmdef with `"includePlatforms": ["Editor"]` does the same for a larger editor-only assembly.

## Custom Inspector

```csharp
using UnityEditor;
using UnityEngine;

[CustomEditor(typeof(WeaponData))]
public class WeaponDataEditor : Editor
{
    public override void OnInspectorGUI()
    {
        serializedObject.Update();

        EditorGUILayout.PropertyField(serializedObject.FindProperty("displayName"));
        EditorGUILayout.PropertyField(serializedObject.FindProperty("damage"));

        var cooldown = serializedObject.FindProperty("cooldownSeconds");
        EditorGUILayout.PropertyField(cooldown);
        if (cooldown.floatValue <= 0f)
            EditorGUILayout.HelpBox("Cooldown should be above zero.", MessageType.Warning);

        serializedObject.ApplyModifiedProperties();
    }
}
```

- Always call `serializedObject.Update()` at the start and `ApplyModifiedProperties()` at the end.
- Modify the target only through serialized properties, or call `Undo.RecordObject(target, "label")` before a direct change and `EditorUtility.SetDirty(target)` after it.

## PropertyDrawer

```csharp
using UnityEditor;
using UnityEngine;

[CustomPropertyDrawer(typeof(MinAttribute))] // your own PropertyAttribute subclass
public class MinDrawer : PropertyDrawer
{
    public override void OnGUI(Rect position, SerializedProperty property, GUIContent label)
    {
        EditorGUI.BeginProperty(position, label, property);
        EditorGUI.PropertyField(position, property, label);
        EditorGUI.EndProperty();
    }
}
```

## EditorWindow and menu items

```csharp
using UnityEditor;
using UnityEngine;

public class LevelAuditWindow : EditorWindow
{
    [MenuItem("Tools/Game/Level Audit")]
    private static void Open() => GetWindow<LevelAuditWindow>("Level Audit");

    private void OnGUI()
    {
        if (GUILayout.Button("Run audit"))
            Debug.Log("Audit run");
    }
}
```

## Gizmos

```csharp
private void OnDrawGizmosSelected()
{
    Gizmos.color = Color.yellow;
    Gizmos.DrawWireSphere(transform.position, range);
}
```

## AssetPostprocessor

```csharp
using UnityEditor;

public class UiTextureRules : AssetPostprocessor
{
    private void OnPreprocessTexture()
    {
        if (!assetPath.StartsWith("Assets/_Project/UI/"))
            return;

        var importer = (TextureImporter)assetImporter;
        importer.mipmapEnabled = false;
        importer.isReadable = false;
    }
}
```

- Import callbacks run on every import. Keep them fast, set only the properties the rule owns, and write only when the value differs.

## Build hooks

```csharp
using UnityEditor.Build;
using UnityEditor.Build.Reporting;

public class PreBuildValidation : IPreprocessBuildWithReport
{
    public int callbackOrder => 0;

    public void OnPreprocessBuild(BuildReport report)
    {
        // Throw BuildFailedException with the asset path to stop the build.
    }
}
```

## Common pitfalls

- A `using UnityEditor;` in a runtime script, which breaks the player build.
- Changing a serialized value directly and never calling `SetDirty`, so the change is lost on save.
- Post-processors that set the same value on every import, causing reimport loops.
- `AssetDatabase` calls inside runtime code.
