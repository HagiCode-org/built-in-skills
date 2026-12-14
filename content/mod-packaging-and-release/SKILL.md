---
name: mod-packaging-and-release
description: >
  Package and release a game mod: project and manifest conventions, never shipping game or Unity DLLs, merging shared
  code into one DLL with ILRepack, versioning and changelog, the pre-release checklist, screenshots and compatibility
  statements, and verifying the produced archive. Use when preparing a mod release, building a distributable zip or
  Thunderstore package, writing a manifest or readme, merging dependencies into one assembly, or before any upload.
  Trigger phrases: package a mod, release a mod, manifest.json, ILRepack, ILMerge, changelog, mod zip, release checklist.
---

# Mod packaging and release

A release is what players install, not what the developer built on their machine. The package must contain only the
mod's own files, load on a clean install, and describe honestly what it needs and what it has been tested on.

## When to use

- Preparing a version for a mod site, the Steam Workshop or a private test group.
- Changing the build so shared code is merged into the mod's own DLL.
- Writing the manifest, the readme, the changelog or the compatibility line.
- Verifying a produced archive before anyone downloads it.

## Core principles

- **Never ship the game's or the engine's DLLs.** This covers `Assembly-CSharp.dll`, `UnityEngine*.dll`, the loader
  and its harmony library when the loader already provides them. Shipping them breaks on the next game update and
  can violate the platform rules.
- **One mod, one main assembly.** Shared code goes into a class library merged into the main DLL. A second DLL in the
  package is a bug unless the loader or the platform asks for it.
- **The package is built from a clean state.** Build from a fresh checkout or a clean output folder, so no stale file
  or local setting leaks in.
- **Version every release.** Use semantic versioning (`MAJOR.MINOR.PATCH`) and write what changed for every version.
- **Test the archive, not the build folder.** Install the produced zip into a clean game install and run it.

## Project and merging

- Keep the mod in one repository with its own solution. Local paths, game folders and secrets go in a local-only
  properties file that is never committed.
- Put shared code in a plain class library with no game references beyond what it needs. Reference it from the mod
  project.
- To merge, use ILRepack (the maintained fork of ILMerge; ILMerge itself is no longer maintained). Either the
  `ILRepack.MSBuild.Task` package or the ILRepack command line works. Mark the library reference so it is merged and
  not copied.

```xml
<ItemGroup>
  <ProjectReference Include="..\MyMod.Shared\MyMod.Shared.csproj" />
</ItemGroup>
<ItemGroup>
  <!-- Game and loader assemblies are referenced, never copied. -->
  <Reference Include="UnityEngine">
    <HintPath>$(GameManagedDir)\UnityEngine.dll</HintPath>
    <Private>false</Private>
  </Reference>
</ItemGroup>
```

- After the merge, run a quick check: the output folder holds one mod DLL and the files the mod declares.
- Merged types should not clash with another mod that merges the same library. Use an internal visibility step if the
  merge tool offers one, and keep the mod's public entry type stable. Check the merge tool's current documentation for
  the option names.
- Types that the engine or the loader finds by name (serialized `MonoBehaviour` types, plugin classes) must keep their
  names and namespaces after the merge.

## Package layout

Use the layout the target platform expects. A common shape for a loader-based mod:

```text
MyMod-1.2.0/
  MyMod.dll            # the one merged assembly
  README.md            # what it does, requirements, config keys, known issues
  CHANGELOG.md         # or a changelog section in the readme
  icon.png             # platform-required size; check the site's current rule
  manifest.json        # for sites that read one (see below)
```

Thunderstore-style `manifest.json` (check the current documentation of the site before uploading):

```json
{
  "name": "MyMod",
  "version_number": "1.2.0",
  "website_url": "https://example.com/mymod",
  "description": "One short line about what the mod does.",
  "dependencies": [ "Author-LibMod-1.0.0" ]
}
```

- Dependencies use the site's identifier format, and each one must exist on that site.
- Never list a dependency the mod does not actually need.

## Versioning and changelog

- Bump `MAJOR` for a breaking change (config keys removed, save format changed), `MINOR` for a new feature, `PATCH` for a
  fix. Keep the version in one place and derive the assembly and manifest versions from it.
- Each changelog entry lists what changed for the player, the game version tested, and any known problem. Write it
  in the language the release page uses.
- For a multi-language release, keep one source of truth per language and check that the versions match.

## Pre-release checklist

- [ ] Build is Release, from a clean output folder.
- [ ] The package contains no game, engine or loader DLL, and no `.pdb`, `.user` or local config.
- [ ] Exactly one mod assembly, or every extra DLL is justified in the readme.
- [ ] Manifest, readme and changelog match the version being released.
- [ ] Declared dependencies exist on the target site and are really needed.
- [ ] Compatibility line states the game version and loader version tested.
- [ ] Screenshots or a short clip show the feature, not the developer's private setup.
- [ ] No personal names, local paths, machine names or secrets appear in any file of the package.
- [ ] Release notes are reviewed by the owner before publishing.

## Verifying the archive

1. Compute and record a hash of the archive.
2. Unzip it into an empty folder and list the contents. Compare with the expected file list.
3. Search the contents for game DLL names, `.pdb` files and absolute paths (`grep -ri` over the extracted folder).
4. Install it into a clean copy of the game or a test profile, start the game, and read the loader log for the mod's
   load line and for errors.
5. Run one feature test and record the result. Report what was tested in game and what was only built.

## Pitfalls

- Shipping a local copy of a dependency that the user is expected to install separately, which causes two copies to
  load.
- Forgetting to bump the version, so players and sites cannot tell builds apart.
- Including the Harmony or loader DLL that the loader already provides, which causes a type conflict.
- Building the release with debug hooks enabled. Check that test-only code is compiled out of release builds (see
  `mod-debug-hooks`).
- Merging a library into two DLLs of the same mod, or merging a library that another installed mod also ships.
- Uploading before the archive has been installed and started once on a clean profile.

## Final report

When you finish a release, state the version, the archive hash, the files in the package, the game and loader versions
tested, and which checks were done in the game versus only in the build. Do not describe a test that did not run.
