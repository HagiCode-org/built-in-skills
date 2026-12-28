---
name: planning-compatibility
description: Planning direction for HagiCode proposals (compatibility). Injected by the HagiCode server during proposal generation (由 HagiCode 服务端在提案生成时注入，不要单独调用). Do not invoke this skill on its own.
---

- Compatibility and cleanup: say plainly which old behaviour, data and interfaces are kept and which are dropped, and list what gets deleted. Typical outputs: a compatibility table in the proposal and removal tasks.

### `compatibility` direction
If enabled, `proposal.md` should include a `Compatibility and cleanup` section.
- For each affected interface, stored data format, setting and client version, say whether it keeps working, is migrated or is dropped.
- When something is dropped, say who is affected and what they will see.
- List the code, configuration, data and documents to delete, and give each a task. Do not keep a compatibility path nobody asked for without saying why.
**Example Compatibility Table**:
| Old item | Keep, migrate or drop | Who is affected | To delete |
|----------|-----------------------|-----------------|-----------|
|          |                       |                 |           |
