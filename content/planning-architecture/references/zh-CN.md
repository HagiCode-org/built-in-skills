- 架构：当变更跨越多个前端模块、服务或分层时，在 design.md 中加入组件或模块架构图，让边界与职责更清晰。

### `architecture` 方向
如果启用，在 `design.md` 中加入架构图，说明每个组件归哪个仓库或分层所有，以及它们之间如何依赖。只改动一个组件的变更可以省略此图。

<!-- include: planning-mermaid-rules -->

**架构图示例**（flowchart LR，每个仓库或分层一个 subgraph）：
```mermaid
flowchart LR
    subgraph FRONT["repos/web：界面"]
        VIEW["提案查看器"]
        PREVIEW["方向预览（new）"]
    end
    subgraph CORE["repos/hagicode-core：后端"]
        API["提案 API"]
        PROMPT["提示词构建器"]
    end
    VIEW --> PREVIEW
    VIEW -->|"加载提案"| API
    API --> PROMPT
```
*说明：查看器只通过提案 API 访问后端；新增的预览只存在于 web。支撑架构章节。*

**契约图示例**（classDiagram，用于跨仓库共享的契约）：
```mermaid
classDiagram
    class DirectionOptionDto {
        +string Id
        +bool Enabled
    }
    class DirectionPreviewDto["DirectionPreviewDto (new)"]
    DirectionPreviewDto ..> DirectionOptionDto : reads Id
```
*说明：新的预览 DTO 依赖 Core 与 Web 共享的既有方向选项 DTO。支撑契约章节。*

**补充：组件树**（可选，用于图无法清楚表达的深层模块层次）：
```
组件层次结构
├── ParentComponent (父组件)
│   ├── ChildComponentA (子组件 A)
│   │   └── GrandChildComponent (孙组件)
│   └── ChildComponentB (子组件 B)
```
