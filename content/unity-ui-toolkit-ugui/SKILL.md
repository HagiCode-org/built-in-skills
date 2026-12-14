---
name: unity-ui-toolkit-ugui
description: >
  Build Unity user interfaces with UGUI and UI Toolkit: Canvas setup and CanvasScaler, anchors and layout cost, EventSystem and the Input System for UI, UXML and USS basics, data binding, and choosing between the two systems.
  Use when creating or fixing a menu, HUD, dialog or settings screen, scaling UI across resolutions, wiring button clicks, choosing UGUI or UI Toolkit, or when asked about UXML, USS, Canvas, RectTransform or EventSystem problems.
---

# Unity UI: UGUI and UI Toolkit

Unity has two UI systems. UGUI is GameObject-based, with Canvas and RectTransform. UI Toolkit is based on UXML documents and USS style sheets, and is the usual choice for editor tools and increasingly for runtime screens. Check the Unity version and the project's existing UI before you pick one: mixing systems on one screen is rarely worth it.

## When to use

- Creating a menu, HUD, dialog, settings screen or inventory grid.
- Scaling UI across phone, tablet and desktop resolutions.
- Buttons that do nothing, clicks that go through the UI, or a broken layout.
- Deciding between UGUI and UI Toolkit for a new screen.

## Core principles

1. Check the Unity version and the project's Input System setting (Project Settings > Player > Active Input Handling). Both UI systems need the EventSystem and input module to match it.
2. Design for the reference resolution, then test the extremes: narrowest and widest aspect ratios, and safe areas on phones.
3. Keep layout simple and static where possible. Layout and rebuild cost grows with the number of elements that change.
4. Separate what a screen shows from the logic that decides it. The screen reads view data; it does not own game state.

## Choosing a system

| Question | Lean toward |
| --- | --- |
| Editor tools, inspectors, editor windows | UI Toolkit |
| Screen with lots of rich text, animation and an existing UGUI prefab library | UGUI |
| New runtime menus where style sheets and templates help | UI Toolkit |
| World-space health bars or nameplates | UGUI (World Space Canvas), or check current UI Toolkit world-space support |
| Team already knows UGUI well and the project is mature | UGUI |

Both are supported; the decision is about team skill, existing assets and features you need. Do not mix both on one screen without a clear boundary.

## UGUI setup

- One root Canvas per screen group. Canvas render modes: Screen Space Overlay (simplest), Screen Space Camera, and World Space.
- Use a CanvasScaler set to Scale With Screen Size, with a reference resolution (for example 1920 x 1080) and Match set to 0.5 as a start. Test on the narrowest and widest aspect you ship.
- Every scene that has UI needs exactly one EventSystem. With the new Input System, use the InputSystemUIInputModule on it instead of the legacy StandaloneInputModule.
- Anchors and pivots decide how UI moves on resize. Anchor an element to the corner or edge it should stay attached to, and stretch anchors only for backgrounds.
- Use `RectTransform` values from the editor rather than code-driven positions, unless the layout is data-driven.

```csharp
using UnityEngine;
using UnityEngine.UI;

public class PauseMenu : MonoBehaviour
{
    [SerializeField] private Button resumeButton;

    private void OnEnable() => resumeButton.onClick.AddListener(Resume);
    private void OnDisable() => resumeButton.onClick.RemoveListener(Resume);

    private void Resume() => gameObject.SetActive(false);
}
```

## Layout cost

- `HorizontalLayoutGroup`, `VerticalLayoutGroup`, `GridLayoutGroup` and `ContentSizeFitter` recalculate when a child changes.
- For a list that updates often, use a fixed-size slot pool and avoid layout groups on the list container.
- Turn off Raycast Target on text and images that do not receive clicks.
- Split a changing element into its own Canvas; a rebuild of one canvas does not redo the others.

## UI Toolkit basics

A UI Toolkit screen has three parts: a UXML document for structure, a USS style sheet for appearance, and a C# script that queries elements and reacts to events. A `UIDocument` component (with a `PanelSettings` asset) hosts it.

```xml
<ui:UXML xmlns:ui="UnityEngine.UIElements">
  <ui:Style src="Hud.uss" />
  <ui:VisualElement class="hud">
    <ui:Label name="score" class="hud__score" text="0" />
    <ui:Button name="pause" text="Pause" />
  </ui:VisualElement>
</ui:UXML>
```

```css
.hud { flex-direction: row; justify-content: space-between; padding: 16px; }
.hud__score { font-size: 32px; color: rgb(255, 255, 255); }
```

```csharp
using UnityEngine;
using UnityEngine.UIElements;

public class HudController : MonoBehaviour
{
    private void OnEnable()
    {
        var root = GetComponent<UIDocument>().rootVisualElement;
        root.Q<Button>("pause").clicked += OnPause;
        root.Q<Label>("score").text = "0";
    }

    private void OnPause() { /* ... */ }
}
```

- Use classes for styles and names for elements you query. Avoid querying by a class name that a designer may change.
- USS is close to CSS but not identical: check the property list in the manual for the version you use.
- Use `Q<T>("name")` once and keep the reference; querying every frame is wasteful.

## Data binding

- UI Toolkit supports binding UI fields to data objects (runtime binding in recent Unity versions). Check the current manual for the exact attributes and interfaces for your version before writing it.
- A simpler, reliable pattern: the controller reads a plain data object and writes to labels when an event fires. Use it when the version of binding in use is not confirmed.
- Keep bound data free of UI types so the same data can drive tests.

## Input for UI

- Use Input System action maps for UI navigation (Navigate, Submit, Cancel) so controllers and keyboards work.
- Disable gameplay action maps while a menu is open, and re-enable them when it closes.
- Test with keyboard, gamepad and touch if the product ships to those.

## Checklist

- [ ] Exactly one EventSystem in the scene, with the input module that matches the project setting.
- [ ] CanvasScaler set and tested at the narrowest and widest aspect ratios.
- [ ] Anchors chosen so elements stay attached to the right edge.
- [ ] Non-interactive graphics have Raycast Target off.
- [ ] Frequently changing UI is on its own Canvas or outside layout groups.
- [ ] Clicks wired in OnEnable and removed in OnDisable.
- [ ] Gameplay input disabled while a menu is open.

## Common pitfalls

- Two EventSystems in one scene, so clicks go to the wrong one.
- Legacy input module with the new Input System, or the reverse.
- Relying on pixel positions that break at other resolutions.
- Layout groups on a list that updates every frame.
- Adding button listeners in Awake and never removing them.
- Mixing UGUI and UI Toolkit on one screen without a clear reason.
