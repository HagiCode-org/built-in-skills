---
name: planning-verification-plan
description: Planning direction for HagiCode proposals (verification-plan). Injected by the HagiCode server during proposal generation (由 HagiCode 服务端在提案生成时注入，不要单独调用). Do not invoke this skill on its own.
---

- Verification and access: state where and how the change will be accepted, how far regression testing goes, and everything that has to be granted before implementation starts. Typical outputs: an acceptance table and an access checklist in the proposal, with matching verification steps in the tasks.

### `verification-plan` direction
If enabled, `proposal.md` should include a `Verification and access` section.
- Acceptance: for each thing to check, name the environment it is checked in (for example a local instance, a real device, a remote host) and the evidence that shows it passed.
- Regression depth: say which tests run and which are deliberately skipped, so the scope is neither open-ended nor silent.
- Needed before start: list every extra directory or repository to write, service to restart or install, account, device and shared resource, so the owner can grant them all at once. Write "none" when nothing is needed. Do not change the repository scope section; list extra access as not yet granted.
- In `tasks.md`, every verification step names its environment.
**Example Acceptance Table**:
| What to check | Environment | Evidence |
|---------------|-------------|----------|
|               |             |          |
**Example Access Checklist**:
| Needed | Why | Granted |
|--------|-----|---------|
|        |     |         |
