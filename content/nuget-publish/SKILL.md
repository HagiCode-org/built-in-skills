---
name: nuget-publish
description: >
  Packaging and publishing NuGet packages: csproj metadata, SemVer and pre-releases, symbols and
  SourceLink, deterministic CI builds, trusted publishing or API keys, and verifying the .nupkg. Use
  when releasing a .NET library, or when the user mentions dotnet pack, snupkg, SourceLink, API key,
  trusted publishing or pre-release.
---

# NuGet publishing

## Purpose

Ship a .NET library as a package that consumers can restore, debug and upgrade safely. The package is a permanent public artifact: a bad version cannot be overwritten, so checks must run before the push.

## When to use

- Creating a new library package or changing its metadata.
- Choosing a version number for a release or pre-release.
- Setting up a CI job that packs and pushes.
- Verifying a package before or after it is published.

## Core principles

1. **Versions are immutable.** Once a version is pushed it cannot be replaced. Test the exact artifact before pushing it.
2. **Follow SemVer.** Breaking public API changes raise the major version; additive changes raise the minor version; fixes raise the patch version.
3. **Build deterministically in CI.** The same commit must produce the same package.
4. **Keep credentials out of the repository.** Use trusted publishing where the registry supports it, or a scoped, short-lived key held as a CI secret.
5. **Read the package, not the project file.** Inspect what actually lands in the `.nupkg`.

## Project metadata

```xml
<PropertyGroup>
  <TargetFrameworks>net8.0;net9.0</TargetFrameworks>
  <PackageId>Contoso.Widgets</PackageId>
  <Version>1.4.0</Version>
  <Authors>Contoso</Authors>
  <Description>Widget parsing and rendering for Contoso services.</Description>
  <PackageLicenseExpression>MIT</PackageLicenseExpression>
  <PackageReadmeFile>README.md</PackageReadmeFile>
  <PackageTags>widgets;parsing</PackageTags>
  <RepositoryUrl>https://github.com/contoso/widgets</RepositoryUrl>
  <RepositoryType>git</RepositoryType>
  <PublishRepositoryUrl>true</PublishRepositoryUrl>
  <EmbedUntrackedSources>true</EmbedUntrackedSources>
  <IncludeSymbols>true</IncludeSymbols>
  <SymbolPackageFormat>snupkg</SymbolPackageFormat>
  <EnablePackageValidation>true</EnablePackageValidation>
</PropertyGroup>

<ItemGroup>
  <None Include="README.md" Pack="true" PackagePath="\" />
</ItemGroup>
```

- Use exactly one of `Version` or `VersionPrefix` plus `VersionSuffix`. Keep the value in one place, such as `Directory.Build.props`, or pass it from the tag in CI.
- `PublishRepositoryUrl` with `EmbedUntrackedSources` gives SourceLink information in the symbol package so debuggers can fetch the source. Confirm the SDK in use produces it for your host.
- Use `PackageLicenseExpression` with a valid SPDX identifier, or `PackageLicenseFile` for a custom licence.
- Check the exact property names and defaults in the docs for your SDK version.

## Deterministic CI build

```bash
dotnet restore --locked-mode
dotnet build -c Release --no-restore -p:ContinuousIntegrationBuild=true
dotnet test -c Release --no-build
dotnet pack -c Release --no-build -o artifacts/packages -p:Version=1.4.0
```

- `ContinuousIntegrationBuild=true` maps source paths so the build does not embed machine-specific paths.
- Build once, test that build, and pack that same output rather than rebuilding.
- Only pass `Version` from a release tag, and fail the job if the tag and the project version disagree.

## SemVer and pre-releases

- `1.4.0-beta.1` is a pre-release and sorts before `1.4.0`. Increment the number after the label for each pre-release.
- Consumers do not get pre-releases unless they ask, so publish risky changes as pre-releases first.
- Never publish a stable version and then change its content. Publish the next patch version.

## Verifying before push

```bash
unzip -l artifacts/packages/Contoso.Widgets.1.4.0.nupkg
unzip -p artifacts/packages/Contoso.Widgets.1.4.0.nupkg Contoso.Widgets.nuspec
```

Check that:

- the `lib/<tfm>/` folders contain the expected assemblies for every target;
- the nuspec has the right id, version, licence, repository URL and description;
- no test assemblies, secrets, `appsettings*.json` with real values, or build logs are included;
- the `.snupkg` exists when symbols are enabled;
- for libraries with public API, package validation reports no unintended breaking change (`EnablePackageValidation` with a baseline version).

Then install the package into a throwaway console project from the local folder and run a smoke test against it.

## Pushing and credentials

- Prefer trusted publishing (OIDC from CI) when the registry offers it for your repository. No long-lived key is stored.
- Otherwise create an API key scoped to the package id and to push only, store it as a masked CI secret, and rotate it on a schedule.
- Push with `dotnet nuget push <file> --source <url> --api-key "$NUGET_API_KEY" --skip-duplicate`. Read the key from the environment; never echo it or pass it on a command line in a log.
- Do not commit `nuget.config` entries that contain credentials.

## Checklist

- [ ] Version follows SemVer and matches the release tag.
- [ ] Metadata includes licence, repository URL and a README.
- [ ] Symbols and SourceLink are included.
- [ ] The package was inspected with `unzip -l` before push.
- [ ] A smoke test consumed the package from a local feed.
- [ ] Credentials come from CI secrets or trusted publishing only.

## Common pitfalls

- Pushing a package from a developer machine with uncommitted changes: the package does not match any commit.
- Forgetting `Pack="true"` on the README: the package ships without it.
- Publishing a `-preview` version with the same number as an earlier attempt that failed: versions are permanent, bump the number.
- Shipping test or sample assemblies in `lib/` because the wildcard included them.
- Breaking a public signature in a minor release: consumers fail at restore or build time.
- Storing the API key in a `.env` or shell history.
