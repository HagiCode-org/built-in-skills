---
name: planning-sequence
description: Planning direction for HagiCode proposals (sequence). Injected by the HagiCode server during proposal generation (由 HagiCode 服务端在提案生成时注入，不要单独调用). Do not invoke this skill on its own.
---

- API sequence: include Mermaid sequence diagrams when request ordering, service hand-offs, or async callbacks matter. Typical outputs: API call sequences in design.md.

### `sequence` direction
If enabled, include an API or cross-service sequence diagram in `design.md`. Show each ordered call and each hand-off between parties, and name the endpoint or method that carries it.

<!-- include: planning-mermaid-rules -->

**Example API Call Sequence Diagram** (a hand-off from the user to the agent run and back):
```mermaid
sequenceDiagram
    participant U as User
    participant W as Web proposal pane
    participant API as Core API
    participant A as Agent run
    U->>W: Choose flowchart and sequence directions
    W->>API: Start proposal with enabled directions
    API->>A: Run ff prompt with the rendered block
    A-->>API: design.md with diagrams
    API-->>W: Proposal result for review
```
*Caption: the agent receives the directions only through the Core API, and the review starts only after design.md is handed back. Supports the Sequence section.*
