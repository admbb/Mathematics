# 数学教材生产工作区

[数学教材统一生产规范](数学教材统一生产规范.md) 覆盖教材创作与既有资料重构。第 2 节列出视觉标准，第 4 节说明分工和交付物，第 5 节提供发布前审校清单。

## Agent 工作目录

| Agent | 规范所列版本 | 职责 | 工作目录 |
| --- | --- | --- | --- |
| MathText | V1.1 | 编写正文与证明，维护统一数学内容源 | [工作目录](MathText_Agent_Workspace/) · [使用说明](MathText_Agent_Workspace/README.md) · [提示词](MathText_Agent_Workspace/docs/MathText_Prompt_V1.1.md) |
| MathSketch | V5.1 | 教材配图与独立题解 | [工作目录](MathSketch_Agent_Workspace/) · [使用说明](MathSketch_Agent_Workspace/README.md) · [提示词](MathSketch_Agent_Workspace/docs/MathSketch_Prompt_V5.1.md) |
| MathVideo | V1.5 | 根据已审校的内容制作教学动画 | [V1.5 工作目录](MathVideo_Agent_Workspace/) · [使用说明](MathVideo_Agent_Workspace/README.md) · [提示词](MathVideo_Agent_Workspace/docs/MathVideo_Prompt_V1.5.md) |
| 讲义与试卷重构 | V2.0 | 从原稿 PDF 生成师生双版、完整工程与单题卡片 | [工作目录](math-agent-workspace/) · [使用说明](math-agent-workspace/README.md) · [提示词](math-agent-workspace/prompts/数学讲义_LaTeX与GeoGebra分步图重构提示词.md) |

## 从模板开始

四类成品均以白底彩色为默认主题。主标题与结论用深蓝，正文与主公式用黑色，辅助构造用砖红，蓝、橙、绿用于对应的数学对象。灰度打印时保留线型、标注或纹理。读者版本与配色分别选择。

| 成品 | 从哪里开始 | 默认彩色 | 灰度打印 |
| --- | --- | --- | --- |
| 正文 | [XeLaTeX 主文件](MathText_Agent_Workspace/templates/chapter/main.tex) · [编辑正文](MathText_Agent_Workspace/templates/chapter/content.tex) | `BookTheme` 取 `color` | `print` |
| 图解 | [预览 A/B/C](MathSketch_Agent_Workspace/templates/index.html) · [编辑图解](MathSketch_Agent_Workspace/templates/content.js) | `theme=color` | `theme=print` |
| 视频 | [课件数据模板](MathVideo_Agent_Workspace/lessons/series.template.json) | `palette_mode` 取 `mode_a` | `mode_b` |
| 讲义与试卷 | [双版源文件](math-agent-workspace/templates/new_lecture_starter/source/) | `theme=color` | 两个入口都设 `theme=print` |

## 同一主题制作多种成品

1. 在[任务单](shared/任务单.md)记下原稿、读者、学习目标和交付范围。新编教材先定稿正文，已有试卷按原稿核题。
2. 用[资源交接示例](MathText_Agent_Workspace/templates/resources.example.json)关联正文、静态图和视频。统一标识、条件和符号，保留各媒介所需的字号和画幅。
3. 按组件说明生成成品。核对[审校记录](MathText_Agent_Workspace/templates/审校记录.md)，修订时只更新受影响的资源。外部插图、已有 PDF 和旧视频需要另行导出相应版本。

## 维护色板

修改 [共享色板](shared/palette.json) 后，在根目录运行 `node shared/sync-theme.mjs`。该命令重新生成两份 TeX 色板、图解 CSS、视频 JSON，并同步讲义绘图 JSON 的 HEX 和 RGB。讲义图层、线宽、填充和标记参数保留在原配置。日常切换主题无需运行同步命令。

## 维护记录

- 2026-12-15　图解与视频共用下标排版。公式写作 `V_{\text{排水}}`，混排文字中的公式用美元符号包裹。图解 SVG 数学标注使用带 x、y 坐标的 text 元素，在 data-tex 中填写公式。旧课件中的制作口号需要移除后再导出。

- 2026-12-15　统一规范 V1.2。数学分数一律上下排版，取消宣传页脚，视频进度只显示已讲与当前步骤。图解和视频共用 MathVideo 工作区的 engine/math_display.js。混排文字用美元符号包住公式，纯公式字段直接写 TeX。外置 SRT 对复杂分式使用 srt_caption 填写中文读法。

- 2026-12-14　统一规范 V1.1。四类成品默认彩色，按需灰度。新增共享色板、任务单、正文三版模板及图解 A/B/C 模板。

- 2026-12-14　归档 MathText V1.0，接入 V1.1 提示词和章节任务单、资源交接示例、审校记录。同步规范中的 MathVideo 版本号至已接入的 V1.5。

- 2026-12-14　归档 MathSketch V5.0 原稿，接入 V5.1 提示词。初版配色已由统一规范 V1.1 更新。

- 2026-12-14　从 `math-agent-workspace_V2.0.zip` 导入讲义与试卷重构工作区，共 158 个文件。第 4.8 节列出交付物，第 5.4 节列出验收项目。

- 2026-12-14　更新统一规范第 2 节和第 5 节，明确 MathVideo 默认使用彩色模式 A。

- 2026-12-14　从 `MathVideo_Agent_Workspace_V1.5.zip` 导入 MathVideo V1.5，共 106 个文件。

- 2026-12-14　收录 V1.0 规范原文，建立工作目录索引。
