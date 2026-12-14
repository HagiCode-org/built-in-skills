---
name: unity-assets-inspection
description: >
  Inspect a Unity game's built files read-only: what lives in globalgamemanagers, level and resources.assets files, StreamingAssets, AssetBundles and Addressables catalogs, how to use UnityPy or AssetRipper-style tools responsibly, and how to find strings, IDs and prefabs before writing a patch.
  Use when asked to look inside a Unity build's data files, list the assets or serialized objects of a game, find a string or prefab name, or plan a mod or translation without changing the game. Never modify game files, and respect the game's licence and terms.
---

# Unity assets inspection (read-only)

This skill covers reading a Unity game's built data to understand it: which files hold what, which objects exist, and where a string or prefab lives. The output is knowledge and notes, not modified game files. Work only on copies, and only where the game's licence, end-user agreement and local law allow the work.

## When to use

- Mapping the data files of a Unity build before a mod, translation or compatibility study.
- Finding a text string, asset name, prefab or serialized ID before writing a patch elsewhere.
- Listing scenes, ScriptableObject-like assets and Addressables groups in a build.
- Checking which Unity version and scripting backend a build uses.

## Core principles

1. Read-only means read-only. Copy the folder first, work on the copy, and prove the original did not change by hashing it before and after.
2. Stay within the rules. Do not decrypt or bypass DRM, anti-cheat, licence checks or online services, and do not interact with live multiplayer servers.
3. Do not redistribute. Extracted art, audio, text or code stays on your machine for the stated purpose, and is never published or bundled in a mod.
4. Treat every game file as untrusted input. Parse it with tools, not by running anything inside it. Run Python tools from a separate scripts directory with `python3 -I`.
5. Check the Unity version. The serialized format and the available tools depend on it.

## Typical Unity build layout

Names vary by game and version. Confirm each one on the copy you have.

| Path (inside `<Game>_Data` or the build folder) | Usually holds |
| --- | --- |
| `globalgamemanagers` | Project-wide manager objects and settings |
| `level0`, `level1`, ... | Serialized scene data for each build scene |
| `sharedassets0.assets`, ... | Assets shared between scenes |
| `resources.assets` | Objects from the Resources folder |
| `StreamingAssets/` | Files copied as is (may include AssetBundles or Addressables data) |
| `StreamingAssets/aa/` | Addressables catalogs and bundles when Addressables is used |
| `*.bundle` or `*.unity3d` | AssetBundles |
| `Managed/Assembly-CSharp.dll` | Game scripts on the Mono backend |
| `GameAssembly.dll` and `il2cpp_data/Metadata/global-metadata.dat` | Game code and metadata on the IL2CPP backend |

The `.dll` files hold code, not assets. Use a .NET decompiler only where the licence permits; it is outside this skill's read-only scope unless the user asks for it.

## Workflow

1. Confirm the right to inspect: licence, terms, and the purpose (study, compatibility, personal use).
2. Make a copy of the install folder in a new empty directory. Never work in the install folder.
3. Hash the original and the copy, then record the hashes.

```bash
find "$ORIGINAL_DIR" -type f -exec sha256sum {} + > "$NOTES_DIR/original.sha256"
```

4. Identify the Unity version from the `.assets` header or the `UnityPlayer` file and the `*_Data` folder name. Record it.
5. List the files, sizes and types. Note which are AssetBundles or Addressables catalogs.
6. Use a read-only tool to list objects by type. Record the type and the name, not the whole content.
7. Search for strings and identifiers in the copy, and write the findings in your own notes.
8. Before any patch is written for another tool, check the hashes again and confirm the original is unchanged.

## Reading serialized objects with UnityPy

UnityPy is a Python library that reads Unity serialized files. Use it on the copy only.

```python
import UnityPy

env = UnityPy.load("<copy>/<Game>_Data/resources.assets")
for obj in env.objects:
    if obj.type.name == "TextAsset":
        data = obj.read()
        print(data.m_Name, len(data.m_Script))
```

- Run it with `python3 -I` from a directory that holds only your script, so nothing in the game folder can shadow an import.
- Read and print names and sizes. Write large extracted output to your notes folder, not the copy's folder.
- Check the library's documentation for the Unity version you are reading; older and newer formats need matching support.

## Community extraction tools

AssetRipper and AssetStudio-style viewers can list, browse and export Unity assets. Use them the same way: on copies, read-only, and with the export kept private.

- Check each tool's licence before you depend on it, and note the version you used.
- Export only what the task needs (for example, one scene's text assets), not the whole game.
- Do not rely on an automatic export to tell you what a patch should change; verify against the game's own data.

## Finding strings, IDs and prefabs

- Plain text search over the copy finds string tables and names, for example `rg -a -o "[ -~]{6,}" file | sort -u | head` to list readable runs.
- Search by object name first. Then look at the object's type and its referenced objects through PPtr links (the `m_PathID` and `m_FileID` fields).
- Record object path IDs and file IDs, plus the Unity version, so the finding can be re-checked later.
- For a prefab, note the root name, its child names and which scene or Addressables group uses it.

## Notes to keep

- Game name, build version, Unity version, scripting backend and the date of inspection.
- Hashes of the original files.
- The list of files, with which tool read each one.
- Object names, types and IDs found, with a short reason each matters.
- What was not inspected, and why.

## Checklist

- [ ] Licence and terms reviewed; purpose recorded.
- [ ] Work done only on a copy in a new empty directory.
- [ ] Original hashed before and after; no change.
- [ ] Unity version and backend recorded.
- [ ] No DRM, licence check or server access bypassed.
- [ ] Extracted content kept private, not redistributed.

## Common pitfalls

- Writing into the install folder, or saving a tool's output next to the originals.
- Assuming a file's name tells you its contents; check the object types.
- Patching a serialized file by hand instead of through the engine's own format.
- Shipping extracted assets inside a mod or a public repository.
- Ignoring the Unity version, which changes the format and the tools that work.
