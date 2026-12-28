---
name: planning-rollout
description: Planning direction for HagiCode proposals (rollout). Injected by the HagiCode server during proposal generation (由 HagiCode 服务端在提案生成时注入，不要单独调用). Do not invoke this skill on its own.
---

- Rollout: describe how the change reaches the running system, including install, restart and release steps, and how to confirm the new version is the one running. Typical outputs: a rollout section in the design and closing tasks.

### `rollout` direction
If enabled, `design.md` should include a `Rollout` section, and `tasks.md` should end with the rollout steps.
- List the steps in order: build, publish, install, restart, data migration. For each, say who does it (the implementing agent or the owner) and on which machine.
- Say how to confirm the new version is running, for example a version number, a build time or a visible behaviour.
- Say how to go back if it fails. Write "no rollout needed" when committing the code is enough.
**Example Rollout Table**:
| Step | Done by | Where | How to confirm |
|------|---------|-------|----------------|
|      |         |       |                |
