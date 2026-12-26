- 增强可视化：当提案涉及用户界面变更时，使用内置的 `visualise` 技能（Claude Code 上列为 `hagi:visualise`）绘制界面原型，让布局、信息密度、颜色角色和状态呈现出文字和 Mermaid 无法表达的内容。流程、时序、状态和数据模型仍使用 Mermaid。

### `enhanced-visualization` 方向
如果启用，对 Mermaid 无法表达的每个可视元素都使用内置的 `visualise` 技能。每个变更界面的可视化原型都属于这类元素，并写入 `proposal.md`。`design.md` 可以在某个元素更适合凭视觉判断时补充更多可视化。

**技能要求**：
- 绘制第一个可视化之前先加载 `visualise` 技能。在 Claude Code 上它列为 `hagi:visualise`。
- 如果本次运行无法使用该技能（用户已关闭它，或 CLI 无法加载它），在摘要中说明这一点，受影响的内容保留 Mermaid 和文字描述，并在 `proposal.md` 中把每个受影响的界面原型画成围栏代码块里的纯 ASCII 线框（每个界面元素一个线框，后面紧跟一行说明）。这一 ASCII 回退只在技能不可用时适用。
- 如果本次运行没有 UI 变更，也没有其他 Mermaid 无法表达的元素，则不需要可视化。不要把这种情况报告为错误。

**保留在 Mermaid 中的内容**：流程、时序、状态生命周期、实体关系和数据模型。不要用 `visualise` 技能重画这些内容。

**可视化格式**：
- 每个增强可视化写成一个 `visualizer` 围栏代码块（只含片段：不要 `<html>`、`<head>` 或 `<body>`），后面紧跟一行说明文字，说明该可视化断言了什么，以及它支撑哪个章节。
- 使用应用的主题变量（`var(--foreground)`、`var(--background)`、`var(--muted-foreground)`、`var(--border)`、`var(--color-background-secondary)`、`var(--border-radius-md)`），不要硬编码颜色、十六进制值或深色模式规则。颜色不是信号：状态和分组要用文字标签和形状来表达。
- 每个可视化只聚焦一个界面元素；大屏幕拆成多个可视化，而不是一个高密度的图。

**技能可用时禁止**：在任何提案工件中使用 ASCII 线框图、制表符线框界面草图或其他文本艺术原型。增强可视化取代它们。

**阶段边界**：可视化属于规划内容。只写入提案工件。产出它们时不得编辑源代码、运行构建或勾选任何任务。

**界面原型示例**（visualizer 围栏，仅使用主题变量）：
```visualizer
<svg width="100%" viewBox="0 0 680 240">
  <rect x="0.5" y="0.5" width="679" height="239" rx="8" style="fill: var(--background); stroke: var(--border); stroke-width: 0.5"/>
  <text x="24" y="36" style="fill: var(--foreground); font-size: 14px; font-weight: 500">登录</text>
  <text x="24" y="70" style="fill: var(--muted-foreground); font-size: 12px">邮箱地址</text>
  <rect x="24" y="80" width="632" height="36" rx="4" style="fill: var(--color-background-secondary); stroke: var(--border); stroke-width: 0.5"/>
  <text x="36" y="103" style="fill: var(--muted-foreground); font-size: 14px">name@company.com</text>
  <text x="24" y="146" style="fill: var(--muted-foreground); font-size: 12px">密码</text>
  <rect x="24" y="156" width="632" height="36" rx="4" style="fill: var(--color-background-secondary); stroke: var(--border); stroke-width: 0.5"/>
  <rect x="24" y="204" width="120" height="28" rx="4" style="fill: var(--foreground)"/>
  <text x="84" y="222" text-anchor="middle" style="fill: var(--background); font-size: 12px">登录</text>
  <text x="160" y="222" style="fill: var(--muted-foreground); font-size: 12px">密码为空时在字段下方显示错误提示</text>
</svg>
```
*说明：登录表单每个凭据一个字段，只有一个主操作。支撑 UI 变更章节。*
