- API 时序：当请求顺序、服务交接或异步回调很关键时，加入 Mermaid 时序图。典型输出是 design.md 里的 API 调用时序图。

### `sequence` 方向
如果启用，在 `design.md` 中加入 API 或跨服务时序图。写出每一步有序调用和每一次交接，并标明承载它的端点或方法。

<!-- include: planning-mermaid-rules -->

**API 调用时序图示例**（从用户交接到 agent 运行，再交回的过程）：
```mermaid
sequenceDiagram
    participant U as 用户
    participant W as Web 提案面板
    participant API as Core API
    participant A as Agent 运行
    U->>W: 选择流程图与时序图方向
    W->>API: 带着已启用的方向发起提案
    API->>A: 用渲染好的方向块运行 ff 提示词
    A-->>API: 返回包含图表的 design.md
    API-->>W: 交回提案结果供审阅
```
*说明：agent 只能通过 Core API 获得方向；design.md 交回后才开始审阅。支撑时序章节。*
