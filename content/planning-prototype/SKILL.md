---
name: planning-prototype
description: Planning direction for HagiCode proposals (prototype). Injected by the HagiCode server during proposal generation (由 HagiCode 服务端在提案生成时注入，不要单独调用). Do not invoke this skill on its own.
---

- Prototype: when UI changes are involved, include an ASCII interface prototype in the proposal artifact so layout, controls, and interaction shape are visible early.

### `prototype` direction
If enabled and the proposal changes UI, include an ASCII interface sketch in `proposal.md`.
**Example ASCII UI Prototype**:
```
┌─────────────────────────────────────────┐
│ User Login                         [×] │
├─────────────────────────────────────────┤
│  Email Address *                       │
│ ┌─────────────────────────────────────┐ │
│ │ user@example.com                   │ │
│ └─────────────────────────────────────┘ │
│  Password *                            │
│ ┌─────────────────────────────────────┐ │
│ │ ••••••••••••••••••••••••••••••••  │ │
│ └─────────────────────────────────────┘ │
│            [Login] [Register]            │
└─────────────────────────────────────────┘
```
