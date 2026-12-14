# MathVideo Agent Workspace — AI Agent 总控执行指南（V 1.5）

成品只写数学内容，不添加制作口号、自评或验算声明。标题、图注、坐标、公式、字幕和答案中的变量下标统一由 LaTeX 或 KaTeX 排在主体右下角。数字用 `a_{1}`，变量用 `S_{n}`，简体中文用正体 `V_{\text{水}}`、`S_{\text{底面积}}`。上下标并存写作 `x_{i}^{2}`。禁止平排、手动偏移和 Unicode 下标。

标题只写数学主题、问题或方法。正文、图注、封面、字幕、页眉页脚均不添加“教材配套精讲”“教材出版级”“同步精讲”等宣传语。所有数学分数均排成上下分式，包括行内文字、角标、坐标、选项、批注、图中标签和答案。主式用 `\dfrac{a}{b}`，行内及角标可用 `\frac{a}{b}`。行高不足时增距、断行或移至独立公式，禁止改成斜线或单字符分数。

只绘制已经开始的步骤。顶部进度、连接箭头、推导、图形、辅助线、点名、读数和字幕按同一分镜时间出现。已讲步骤可弱化，当前步骤突出，未讲内容完全隐藏，不画浅灰预告、空框、编号、虚影或末尾箭头。跳转、回退和换章时按当前时刻重建，清除后续内容。 画面内字幕使用上下分式。外置 SRT 用中文读法，复杂表达式在 `srt_caption` 单独指定。

> **本文件供 AI Coding Agent（Claude Code / Codex / Cursor / Gemini / Windsurf 等）自动读取。**
> 收到任意数学题目或知识点后，你必须严格按照本指南及 `docs/MathVideo_Prompt_V1.5.md` 执行，从审题验算到视频编码与打包交付，做到**零跳步、零错字、零溢出、可复现**。

---

## 一、核心规范文件索引（必读）

1. **`docs/MathVideo_Prompt_V1.5.md`** — 教材出版级数学教学动画视频主规范（V 1.5 锁版：视觉色板、简体 SC 字形、KaTeX 上下标、审题开篇、Stepper、累计推导链、多解法分章隔离、三比例封面、Fail-Fast 清单）。
2. **`docs/AGENT_WORKFLOW_GUIDE.md`** — 端到端 10 步实战 SOP、Python 数值验算模板、KaTeX/f-string 转义防坑手册与常见问题排查。
3. **`docs/TEMPLATE_DEVELOPMENT_GUIDE.md`** — 新题画布模板与三比例封面开发手册（如何定制左栏 SVG + KaTeX 覆盖层、实时仪表盘与右栏累计推导链）。

---

## 二、铁律摘要（违反任一条均视为不合格）

- **数学零跳步**：先用 Python 对所有解法做解析与数值双重验算（误差 `< 1e-10`）；任何最值、相切取等、去绝对值、单调性判断都必须有严格证明，严禁“直观显然”。
- **严格遵从用户约束**：若用户指定了解法顺序、建系原点或禁用某中间转化，必须 100% 照办，不得擅自改道。
- **确定性渲染**：严格使用 `HTML + 本地 assets/katex + 内联 SVG + Playwright + FFmpeg`，严禁使用生图/生视频模型代替数学绘制。
- **国标简体 SC 锁死**：绝不依赖系统默认字体或 `index=0` 的 TTC；必须通过 `engine/typography.py` 自动抽取独立 SC 字体并通过 `fontTools` cmap 0 缺失检查与 `font_probe_sc.png` 核验。
- **KaTeX 上下标零泄漏**：所有变量下标必须花括号包裹（如 `$d_{1}$`、`$T_{2}$`）；严禁 `d1` 平排、严禁 Unicode 下标 `₁₂`、严禁 `①②③` 特殊圈码（步骤统一 `1. 2. 3.`）、严禁 DOM 中残留 `$` 或 `_{`。
- **教学可视化三件套**：复杂题/动点题/多解法题默认必配 `15–20 s` **审题与破题脉络开篇（`intro`）**、顶部 **Stepper 进度胶囊条**、右栏 **累计推导链**（禁止单步闪现清空前序步骤）与左栏 **实时数值仪表盘**。
- **先预检再编码**：编码任何 MP4 之前，**必须**先运行 `python3 main.py --step preview` 并用图像查看工具逐张目视检查关键帧、终帧、对比表与封面，确认零重叠、零转义错字、右栏不压底线 `y = 882` 后再开始分段编码。
- **分步防超时**：使用模块化 CLI 分批执行（`preview` → `covers` → `intro` → `m1..mN` → `concat` → `pack`），局部修改只需重跑受影响的单个 `mX` 与 `concat`。

---

## 三、收到新题目时的标准执行命令链

```bash
# 0. 首次运行先做环境体检（检查 Playwright/Chromium、FFmpeg/FFprobe、fontTools、SC 字体）
python3 scripts/verify_env.py

# 1. 编写数学验算脚本（临时运行确认所有解法结论完全一致，误差 < 1e-10）
# 2. 基于 lessons/series.template.json 编写 lessons/series.json
# 3. 基于 templates/lesson_canvas_starter.py 编写本题主画布模板，并在 templates/cover_base.py 中注入本题封面主图 SVG
# 4. 更新 main.py 指向新模板并先执行静态预检（几秒内完成）
python3 main.py --step preview

# 5. 【强制】逐张查看 output/_tmp_html/prev_*.png，确认排版/公式/图形全部无误后再渲染视频
python3 main.py --step covers
python3 main.py --step intro
python3 main.py --step m1
python3 main.py --step m2
# ... 按实际解法数量依次执行 m3, m4, ...
python3 main.py --step concat

# 6. 生成干净交付压缩包（自动剔除 fonts/、__pycache__/、_tmp_html/）
python3 main.py --step pack
```

---

## 四、最终交付物核对

交付时必须同时确认以下文件真实存在且 `output/validation.json` 中全部 `status == "PASS"`：
1. `output/<lesson_id>/lesson.mp4`（完整分章合集，1920×1080，30 FPS，H.264 `yuv420p`）
2. `output/<lesson_id>/intro.mp4` 及 `method_01.mp4` ~ `method_0N.mp4`（各章独立视频）
3. `output/<lesson_id>/cover_16x9.png`（1920×1080）、`cover_4x3.png`（1600×1200）、`cover_3x4.png`（1200×1600）
4. `output/font_probe_sc.png`、`output/validation.json`、`output/explanation.md`、`output/<lesson_id>/captions.srt`
5. `output/<lesson_id>_deliverable.zip`（干净可复现源码与成品合集包，不含系统字体二进制）
