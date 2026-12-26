---
name: planning-flowchart
description: Planning direction for HagiCode proposals (flowchart). Injected by the HagiCode server during proposal generation (由 HagiCode 服务端在提案生成时注入，不要单独调用). Do not invoke this skill on its own.
---

- Interaction flow: include Mermaid flowcharts when they clarify how users, data, or system states move through the proposal. Typical outputs: proposal interaction flows and design data-flow diagrams.

### `flowchart` direction
If enabled, include Mermaid flowcharts when they help explain interaction steps or design data flow. Choose the diagram type that fits the content: a flowchart for steps and data flow, a state diagram for status lifecycles, an ER diagram for data-model changes, and a flowchart with subgraphs for traceability from requirement to decision to task in `design.md`.

<!-- include: planning-mermaid-rules -->

**Example Mermaid Interaction Flow**:
```mermaid
sequenceDiagram
    participant U as User
    participant UI as Login Screen
    participant API as Backend API
    participant DB as Database
    U->>UI: Click login button
    UI->>API: POST /api/auth/login
    API->>DB: Verify credentials
    DB-->>API: Return user info
    API-->>UI: Return auth result
```
**Example Data Flow Diagram**:
```mermaid
flowchart TD
    A[User Input] --> B[Validate Request]
    B -->|Validation Failed| C[Return Error]
    B -->|Validation Success| D[Process Business Logic]
    D --> E[Update Database]
    E --> F[Return Success Response]
```
**Example Status Lifecycle** (stateDiagram-v2, for a status with a trigger on every move):
```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Proposed : submit
    Proposed --> Approved : accept
    Proposed --> Draft : request changes
    Approved --> Applied : apply
    Applied --> [*]
```
*Caption: every status move has a named trigger and no state is unreachable. Supports the Decisions section.*

**Example Data Model Change** (erDiagram, for keyed relationships):
```mermaid
erDiagram
    PROPOSAL ||--o{ PLANNING_DIRECTION : "selects"
    PLANNING_DIRECTION ||--o{ FRAGMENT : "is written as"
    FRAGMENT {
        string direction_id PK, FK
        string locale PK
    }
```
*Caption: a fragment is keyed by its direction and locale, and each direction selects its fragments. Supports the Data Model section.*

**Example Requirement-to-Task Traceability** (flowchart with subgraphs):
```mermaid
flowchart LR
    subgraph SPEC["Requirements"]; R1["Preview shows diagram"]; R2["Source stays reachable"]; end
    subgraph DEC["Decisions"]; D1["D1 render by syntax"]; end
    subgraph TASK["Tasks"]; T1["2.3 PreviewSnippet"]; T2["2.4 replace pre blocks"]; end
    R1 --> D1 --> T1
    R2 --> D1 --> T2
```
*Caption: every requirement reaches a decision and a task; a requirement without an arrow to a task is a gap. Supports the Traceability section.*

**Example Cross-Repository Data Flow** (flowchart LR, one subgraph per repository):
```mermaid
flowchart LR
    subgraph LIBS["repos/Hagicode.Libs"]; PROV["Provider question event (new)"]; end
    subgraph CORE["repos/hagicode-core"]; SVC["Session service"]; end
    subgraph WEB["repos/web"]; UI["Question card"]; end
    PROV -->|"question event"| SVC -->|"realtime push"| UI
```
*Caption: a question raised by a provider reaches the card only through the session service. Supports the Interaction section.*
