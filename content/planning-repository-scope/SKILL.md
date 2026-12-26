---
name: planning-repository-scope
description: Planning direction for HagiCode proposals (repository-scope). Injected by the HagiCode server during proposal generation (由 HagiCode 服务端在提案生成时注入，不要单独调用). Do not invoke this skill on its own.
---

- Repository scope: use the authoritative repository scope contract supplied for this run. For proposal.md, preserve its confirmed entries and permission markers exactly; do not infer repositories or permissions. A row marked as covering the project and all repositories under it stays one row for that project path; do not expand it into repositories.
