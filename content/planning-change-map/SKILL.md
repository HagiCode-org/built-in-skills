---
name: planning-change-map
description: Planning direction for HagiCode proposals (change-map). Injected by the HagiCode server during proposal generation (由 HagiCode 服务端在提案生成时注入，不要单独调用). Do not invoke this skill on its own.
---

- Change map: include structured file-impact views so readers can immediately see which files or modules change, why they change, and where the implementation work lands. Typical outputs: a proposal code change table plus a design code change inventory.

### `change-map` direction
If enabled, `proposal.md` should include a structured code change table, and `design.md` can expand it into a more detailed inventory.
**Example Code Change Table**:
| File Path | Change Type | Change Reason | Impact Scope |
|-----------|-------------|---------------|--------------|
|           |             |               |              |
**Example Detailed Code Change Inventory**:
| File Path | Change Type | Change Description | Affected Module |
|-----------|-------------|-------------------|-----------------|
|           |             |                   |                 |
