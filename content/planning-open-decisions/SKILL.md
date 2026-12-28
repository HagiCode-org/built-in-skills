---
name: planning-open-decisions
description: Planning direction for HagiCode proposals (open-decisions). Injected by the HagiCode server during proposal generation (由 HagiCode 服务端在提案生成时注入，不要单独调用). Do not invoke this skill on its own.
---

- Open decisions: collect the choices only the owner can make, each with options, a recommendation and what happens without a reply. Typical outputs: a short decision table in the proposal.

### `open-decisions` direction
If enabled, `proposal.md` should include an `Open decisions` section.
- List only choices that change what gets built and that cannot be settled from the request, the code or a sensible default. Settle everything else yourself and record it under Decisions in `design.md`.
- Give each question two or more concrete options, the one you recommend with its reason, and what implementation will do if the owner does not answer.
- Write "none" when there is nothing to decide. Do not invent questions to fill the table.
**Example Decision Table**:
| Question | Options | Recommended | Without a reply |
|----------|---------|-------------|-----------------|
|          |         |             |                 |
