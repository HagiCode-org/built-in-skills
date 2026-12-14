---
name: mod-debug-hooks
description: >
  Design test-only debug hooks for a game mod: a debug layer that is active only when explicitly enabled, overrides
  for inputs the mod cannot make true in a test (online state, another mod's presence, remote counts), a command
  channel for driving tests, screenshot and log capture for verification, keeping debug code out of releases, and
  reproducible test scenarios. Use when a mod depends on Steam, a server, another mod or a random outcome and tests
  need to force that state. Trigger phrases: debug hook, test mode, override input, command channel, screenshot in
  game, reproducible test, debug build, leaking debug code.
---

# Mod debug hooks

Some mod behaviour depends on facts a test machine cannot produce on demand: how many subscribers an item has, whether
another mod is installed and running, whether the platform is online, a rare random result. A debug hook lets a test
force such a fact, while the release build behaves exactly as shipped. The hook is a test tool, not a feature.

## When to use

- A rule reads an outside input (platform state, server response, another mod's state, a clock, a random roll).
- An in-game test needs a state that takes hours to reach in normal play.
- You need screenshots or logs from a specific scene as proof for a test report.
- A bug only appears with a particular combination of inputs.

## Core principles

- **Off by default, and off in release.** The hook is live only when a developer turns it on explicitly (a build
  symbol, a config file the release never ships, or a loader-visible flag). A stray file in the folder must not enable it.
- **Override the seam, not the rules.** Put the outside read behind one small interface. The rules take plain values.
  The debug layer replaces the source, so the tested code is the shipped code.
- **Changes live in memory.** A hook changes state for the running session only, unless the test deliberately writes a
  test save. Restart returns to the real source.
- **Every override is announced.** When an override is used, the log says so, and the command's answer says the value
  is simulated. A test result must never look like a real one.
- **Guard the channel.** A command channel reachable from outside the game must be local-only and must refuse writes
  unless enabled.

## The seam

```csharp
using System.Collections.Generic;

public interface ISubscriberSource
{
    int GetSubscriberCount(string itemId);
}

// The real source reads the platform. Only this class knows about the platform API.
public sealed class PlatformSubscriberSource : ISubscriberSource
{
    public int GetSubscriberCount(string itemId) => /* platform call, may fail */ 0;
}

// The debug source is used only when the hook is enabled. It returns what the test set.
public sealed class OverriddenSubscriberSource : ISubscriberSource
{
    private readonly Dictionary<string, int> _values = new();
    public void Set(string itemId, int value) => _values[itemId] = value;
    public void Clear() => _values.Clear();
    public int GetSubscriberCount(string itemId) =>
        _values.TryGetValue(itemId, out var v) ? v : int.MinValue; // sentinel: no override
}
```

The rule code receives an `ISubscriberSource` and is unit tested with a plain fake. The game host picks the real source
unless the debug gate is on, and then wraps it so an unset value falls back to the real read.

## The gate

```csharp
public static class DebugGate
{
    // Compile-time: the release configuration defines nothing, so the code below is removed.
#if MOD_DEBUG_HOOKS
    public static bool Enabled => File.Exists(Path.Combine(ModFolder, "debug.enabled"));
#else
    public static bool Enabled => false;
#endif
}
```

- Use a compile-time symbol for code that must not exist in release, and a runtime check only for behaviour that can
  be shipped safely. A runtime check on a file alone is weaker: a file can be copied into a release folder.
- Decide the gate once per session and re-read it when the input is read, not once forever.
- Decide the gate with a pure function over plain values, so it can be unit tested.

## Command channel

A test driver needs to send commands to the running game. Options, from simplest to most capable:

1. A file the mod polls: a command file with a nonce, the mod runs it and writes a result file. Simple and robust;
   latency is one poll interval.
2. A loopback-only HTTP listener owned by a debug plugin, with a token header and POST only for commands.
3. A loader-provided console or command registry, if the loader offers one.

Whatever the transport, follow these rules:

- Each command has a name, typed arguments and a documented result. Unknown names and bad arguments return an error;
  nothing is guessed.
- Each command runs on the game's main thread. Queue it from the transport and execute it in `Update`.
- Commands that write the save run only against the designated test save, and the hook refuses them otherwise.
- Commands are idempotent where possible, and every run is logged with its arguments.

## Screenshots and logs as evidence

```csharp
using System.Collections;
using UnityEngine;

static IEnumerator CaptureAfterFrame(string path)
{
    yield return new WaitForEndOfFrame();   // the frame is complete before the capture
    ScreenCapture.CaptureScreenshot(path);
}
```

- `ScreenCapture.CaptureScreenshot` writes the file at the end of the frame; the file may appear a moment later. Poll
  for it before reading.
- Name captures with the test id, the game version, the step and the time, so a report links to them directly.
- Keep the mod's log lines specific (command, inputs, decision, outcome) so a report can be checked from the log alone.

## Scenarios

- Write each scenario as a list of steps: starting save, debug state set, action, expected result, where the evidence
  is. Keep scenarios in the repository so they can be replayed.
- Start from a known save and a known build every time. Restore from a backup when the test writes the save.
- Test the release path too: with the gate off, the same scenario must show the real behaviour, not the simulated one.

## Keeping debug code out of releases

- Put hook code in its own folder and assembly. The release project does not reference it.
- Compile hook-only code behind the symbol; make the release build fail if the symbol leaks into it.
- Search the release package for the hook's command names and file names before publishing (see
  `mod-packaging-and-release`).
- Never commit local debug state files or test saves.

## Pitfalls

- A gate that is on by default, or that reads a file a player could leave in the folder.
- An override that persists after restart and silently changes real behaviour.
- A command channel that listens on all network interfaces.
- Using a debug hook as the only test: the real source path must also be exercised at least once.
- Screenshots taken before the UI finished animating, or logging a simulated value without saying so.

## Checklist

- [ ] The hook is off in release builds and off unless enabled explicitly.
- [ ] The outside input is read through one seam; rules take plain values and have unit tests.
- [ ] Overrides are memory-only, or limited to the designated test save.
- [ ] Every override is logged and reported as simulated.
- [ ] The command channel is local-only and rejects unknown or invalid commands.
- [ ] Scenarios are written down, reproducible, and include a run with the gate off.
- [ ] No debug symbols, command names or test files appear in the release package.
