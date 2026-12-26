---
name: planning-architecture
description: Planning direction for HagiCode proposals (architecture). Injected by the HagiCode server during proposal generation (由 HagiCode 服务端在提案生成时注入，不要单独调用). Do not invoke this skill on its own.
---

- Architecture: include a component or module architecture diagram in design.md when the change spans multiple frontend blocks, services, or layers and ownership boundaries need to be visible.

### `architecture` direction
If enabled, include an architecture diagram in `design.md` that shows which repository or layer owns each component and how they depend on each other. A change that touches one component may omit the diagram.

<!-- include: planning-mermaid-rules -->

**Example Architecture Diagram** (flowchart LR, one subgraph per repository or layer):
```mermaid
flowchart LR
    subgraph FRONT["repos/web: UI"]
        VIEW["Proposal viewer"]
        PREVIEW["Direction preview (new)"]
    end
    subgraph CORE["repos/hagicode-core: backend"]
        API["Proposal API"]
        PROMPT["Prompt builder"]
    end
    VIEW --> PREVIEW
    VIEW -->|"load proposal"| API
    API --> PROMPT
```
*Caption: the viewer reaches the backend only through the Proposal API; the new preview is web-only. Supports the Architecture section.*

**Example Contract Diagram** (classDiagram, for a contract shared across repositories):
```mermaid
classDiagram
    class DirectionOptionDto {
        +string Id
        +bool Enabled
    }
    class DirectionPreviewDto["DirectionPreviewDto (new)"]
    DirectionPreviewDto ..> DirectionOptionDto : reads Id
```
*Caption: the new preview DTO depends on the existing option DTO that Core and Web share. Supports the Contracts section.*

**Supplement: component tree** (optional, for a deep module hierarchy that a diagram would not show well):
```
Component Hierarchy
├── ParentComponent (parent)
│   ├── ChildComponentA (child A)
│   │   └── GrandChildComponent (grandchild)
│   └── ChildComponentB (child B)
```
