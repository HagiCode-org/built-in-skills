- 交互流程：当需要说明用户路径、数据流向或系统状态变化时，加入 Mermaid 流程图。典型输出包括 proposal 里的交互流程图和 design 里的数据流图。

### `flowchart` 方向
如果启用，当流程或数据流有助于理解时，加入 Mermaid 流程图。按内容选择合适的图类型：步骤与数据流用流程图，状态生命周期用状态图，数据模型变化用 ER 图，需求到决策再到任务的追溯用带 subgraph 的流程图，写在 `design.md` 中。

<!-- include: planning-mermaid-rules -->

**Mermaid 交互流程示例**：
```mermaid
sequenceDiagram
    participant U as 用户
    participant UI as 登录界面
    participant API as 后端API
    participant DB as 数据库
    U->>UI: 点击登录按钮
    UI->>API: POST /api/auth/login
    API->>DB: 验证凭据
    DB-->>API: 返回用户信息
    API-->>UI: 返回认证结果
```
**数据流图示例**：
```mermaid
flowchart TD
    A[用户输入] --> B[验证请求]
    B -->|验证失败| C[返回错误]
    B -->|验证成功| D[处理业务逻辑]
    D --> E[更新数据库]
    E --> F[返回成功响应]
```
**状态生命周期示例**（stateDiagram-v2，用于每次状态变化都有明确触发条件的状态）：
```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Proposed : submit
    Proposed --> Approved : accept
    Proposed --> Draft : request changes
    Approved --> Applied : apply
    Applied --> [*]
```
*说明：每次状态变化都有命名的触发条件，没有不可达的状态。支撑决策章节。*

**数据模型变化示例**（erDiagram，用于带主键和外键关系的模型）：
```mermaid
erDiagram
    PROPOSAL ||--o{ PLANNING_DIRECTION : "selects"
    PLANNING_DIRECTION ||--o{ FRAGMENT : "is written as"
    FRAGMENT {
        string direction_id PK, FK
        string locale PK
    }
```
*说明：片段由方向和语言共同定位，每个方向选择其片段。支撑数据模型章节。*

**需求到任务的追溯示例**（带 subgraph 的流程图）：
```mermaid
flowchart LR
    subgraph SPEC["需求"]; R1["预览显示图表"]; R2["源码可以访问"]; end
    subgraph DEC["决策"]; D1["D1 按语法渲染"]; end
    subgraph TASK["任务"]; T1["2.3 PreviewSnippet"]; T2["2.4 替换 pre 块"]; end
    R1 --> D1 --> T1
    R2 --> D1 --> T2
```
*说明：每个需求都能追溯到决策和任务；没有指向任务的需求就是缺口。支撑追溯章节。*

**跨仓库数据流示例**（flowchart LR，每个仓库一个 subgraph）：
```mermaid
flowchart LR
    subgraph LIBS["repos/Hagicode.Libs"]; PROV["提供方提问事件（new）"]; end
    subgraph CORE["repos/hagicode-core"]; SVC["会话服务"]; end
    subgraph WEB["repos/web"]; UI["提问卡片"]; end
    PROV -->|"提问事件"| SVC -->|"实时推送"| UI
```
*说明：提供方发出的提问只能经会话服务到达卡片。支撑交互章节。*
