# AGENTS.md — 数学讲义与试卷 LaTeX + GeoGebra 分步图重构 Agent 执行指南（V2.0）

成品只写数学内容，不添加制作口号、自评或验算声明。标题、图注、坐标、公式、字幕和答案中的变量下标统一由 LaTeX 或 KaTeX 排在主体右下角。数字用 `a_{1}`，变量用 `S_{n}`，简体中文用正体 `V_{\text{水}}`、`S_{\text{底面积}}`。上下标并存写作 `x_{i}^{2}`。禁止平排、手动偏移和 Unicode 下标。

> **GitHub 标准仓库**：`https://github.com/admbb/math-agent-workspace`

> 本文件面向所有具备终端、Python 3 与 LuaLaTeX 能力的 AI Agent（Gemini / Claude Code / Codex / Cursor 等）。当用户提供一个数学讲义或试卷 PDF 并要求按本工作区规范重构时，请**严格按以下 7 步 SOP 执行**，不得跳步；未完成全题 Python 验算、未通过第 6 步零警告与逐页视觉复核，不得交付。

---

## 一、核心优先级与不可违背底线

**数学正确性 > 排版规范性 > 推导逻辑清晰 > 阅读舒适度 > 视觉美观**

1. **全题 Python 数学验算（零笔误底线）**：每道例题、课后习题（含填空、计算、数独/填数、应用题、几何求值）在写入 `content.tex` 之前，必须编写 Python 脚本独立验算结果、边界条件与多解情况；若原稿答案或印刷有误，必须实事求是纠正并在交付说明中标注。
2. **零几何编造**：所有例题图形与关键几何习题图必须由解析坐标或几何约束求解生成（复用 `engine/mathgeo_pipeline.py`），同步导出可编辑 `.ggb` 与分步 `.tikz.tex`；直角符号必须调用 `\mgRightAngle{P1}{Vertex}{P2}`（**顶点居中且必须为命名坐标**），立体图形（楼梯、正方体、圆锥/圆台等）必须用精确三维轴测投影公式计算顶点，禁止凭肉眼手绘假直角或错位透视。
3. **单源双版 + 强题解视觉分层（`tex_core/` v1.1）**：一份 `content.tex` 同时驱动 `student.tex` 与 `teacher.tex`。两版共用同一套 `tex_core/classes/mathexam.cls`（默认 `theme=color`），**不限页数，以舒展易读为最高视觉原则**：
   - 题干区：满宽纯黑正文 + 深藏青实心圆角胶囊题号徽章（`\exampletitle` / `\exercisetitle`）+ 题间自动细线分隔（`\mg@probsep`）；同一题的 `(2)` 子问使用 `\textwithfig*` 避免多余分隔线；
   - 教师解析区：统一缩进视觉分区，含蓝色竖条浅底 `analysis`、翠绿徽章+深墨灰正文可自然跨页 `solution`、暖琥珀竖条浅底 `remark`，以及不可拆页的 `stepgallery` 分步图廊；
   - `theme=print` 黑白打印模式自动降级为高对比灰度，不丢失层级。
4. **简洁正式，零页首多余空白**：首页抬头仅保留 `\course`、`\title` 与双线分隔（不写 `\subtitle` 与 `\notice`）；学生版 `solution` 留白锁定为不带星号的 `\vspace{#1}`（换页自动截断），页边距锁定为 `top=18mm, bottom=18mm, headsep=5mm`。
5. **默认四件套交付（必含 300 DPI「一题一图」）**：无论用户是否单独提醒，每次完成一份讲义或试卷重构后，默认一键输出并交付 **4 份成品**（教师解析版 PDF + 学生讲义版 PDF + 完整工程 ZIP + 300 DPI 白底无答案单题 PNG 卡片集 `一题一图.zip`）。
6. **不污染系统环境**：所有自定义 `.cls` 与 `.sty` 均位于 `tex_core/`，编译时一律通过环境变量 `TEXINPUTS="<abs>/tex_core/classes:<abs>/tex_core/styles:"` 注入。

---

## 二、标准 7 步执行 SOP

### 第 1 步：一键环境自检
在工作区根目录运行环境健康检查，确认 `lualatex`、`pdftoppm`、`pdffonts`、CJK 字体与 Python 依赖全部 `PASS`：
```bash
python3 scripts/verify_env.py
```

### 第 2 步：原稿逐页读取与全题 Python 数学验算
1. 逐页读取用户提供的源 PDF（文字提取 + 渲染页面图片核对几何图与图表），完整记录：
   - 讲次与主标题（如 `第 XX 讲\quad 专题名称`）；
   - 内容综述、教法指导（若原稿有）；
   - 全部例题与课后习题（题干、已知数据、原题图、填空位、选项、子问）。
2. 在 `work/<lecture_slug>/verify_math.py` 中编写独立的 Python 验算脚本，对**每一道题**的数值、解集、唯一性或几何关系进行程序验证，确保 100% 数学正确（发现原卷勘误时保留验算记录）。

### 第 3 步：初始化新讲义目录
复制 `templates/new_lecture_starter/` 为 `work/<lecture_slug>/`（如 `work/lecture27/`）：
```bash
cp -r templates/new_lecture_starter work/lecture27
```

### 第 4 步：批量生成可编辑 `.ggb` 与语义分步 TikZ 图
1. 参照 `examples/lecture26_complete/build_lecture26_specs.py` 与 `templates/new_lecture_starter/problem_spec_template/`，为需要配图的例题/习题编写精确的 `construction.json`、`semantics.json`、`steps.json`（或专用语义绘图脚本）：
   - `step-01`：原题图（与原题条件 100% 一致）；
   - `step-02` ~ `step-0N`（建议共 3–4 步）：循序渐进展示「辅助构造 → 全等/相似/割补转化 → 得出结论」；
   - 同一对象跨步骤保持颜色与语义一致（`geo` 黑、`auxred` 砖红辅助线、`hlblue`/`hlorange`/`hlgreen` 对照区域）。
2. 调用 `engine/mathgeo_pipeline.py` 批量执行，将生成的 `geometry.ggb` 与 `step-*.tikz.tex` 输出至 `work/<lecture_slug>/figures/<problem_id>/`，并确认五维审计全部通过。

### 第 5 步：编写单源 `content.tex`（带标准题目标记）
在 `work/<lecture_slug>/source/content.tex` 中编写正文（可直接对照 `examples/lecture26_complete/source/content.tex` 与 `templates/new_lecture_starter/source/content.tex`）：
- **标准单题注释标记（供「一题一图」精准切分）**：每道独立例题与习题前，统一写入单独一行注释：
  ```latex
  % ---------- 例 1-1 ----------
  ```
  或
  ```latex
  % ---------- 习题 1 ----------
  ```
  同一习题下的 `(1)` / `(2)` 子问放在同一个标记块内，其中 `(2)` 若带右图请使用 `\textwithfig*`（不画多余分隔线）。
- 抬头仅写 `\course{...}`、`\title{...}`、`\makemathtitle`；
- 一级栏目使用 `\lecturesection{...}`；试卷大题使用 `\questiongroup{...}{...}`；
- 左文右图使用 `\textwithfig[0.64]{题干}{\mgstepfig[0.95\linewidth]{Color}{../figures/<pid>/step-01.tikz.tex}}{例 X-X 原题图}`；
- 教师版专属内容分别放入 `teacherguide`、`analysis`、`teachersteps`（内含 `stepgallery`）、`solution[3.2cm]`、`remark`；若在 `content.tex` 中使用 `\ifmath@teacher`，务必包裹在 `\makeatletter ... \makeatother` 内；
- 填空统一使用 `\fillin[1.7cm]{答案}`（双版兼容文本与数学模式）；选择题统一使用 `\fourchoices{A}{B}{C}{D}`；
- 特殊定义新运算符号（如 `▲`、`■`、`●`）切勿直接使用缺失字形的 `\blacktriangle` / `\square`，改用内联 TikZ 矢量小图标宏，确保 `missing_chars == 0`；
- 长串中文顿号数字序列（如 `2、3、4、5、6、7、11、14`）改用带空格的半角逗号 `$2, 3, 4, \dots$` 或在标点后留断行空间，确保 `overfull_hbox_count == 0`。

### 第 6 步：自动化双版编译、零警告审计与逐页视觉复核
运行统一编译审计脚本：
```bash
python3 engine/audit_build.py --lecture-dir work/lecture27 --name lecture27
```
检查 `work/lecture27/audit/report.json`，**必须同时满足全部硬指标**：
- `student.ok == true` 且 `teacher.ok == true`
- `overfull_hbox_count == 0`、`overfull_vbox_count == 0`
- `undefined_refs == 0`、`missing_chars == 0`、`unused_options == 0`
- `all_fonts_embedded == true`

随后使用看图工具检查 `work/lecture27/previews/` 下的**所有页面**（至少完整巡检首页、例题分步图页、跨页顶部、习题页与尾页），对照 `docs/03_pitfalls_and_qa_checklist.md` 逐项排查：
- 无标签压线、无文字截断、无换页顶部多余空白；
- 题干与解析分层清晰、学生版与教师版视觉风格完全一致；
- 如发现任何瑕疵，回改源码后重新执行 `audit_build.py` 并再次复核。

### 第 7 步：一键打包默认四件套（含 300 DPI「一题一图」）
运行发布脚本（默认自动调用 `engine/export_problem_cards.py` 生成 300 DPI 白底无答案单题 PNG 卡片集）：
```bash
python3 engine/package_release.py \
  --lecture-dir work/lecture27 \
  --lecture-name lecture27 \
  --title "第27讲_专题名称" \
  --out-dir release_out
```
如需单独重跑「一题一图」（或调整 DPI）：
```bash
python3 engine/export_problem_cards.py \
  --lecture-dir work/lecture27 \
  --title "第27讲_专题名称" \
  --out-dir release_out \
  --dpi 300
```
抽检生成的单题 PNG 卡片（确认无裁切、无页眉页脚、无答案泄露、宽度统一），确认无误后向用户交付 `release_out/` 下的 **4 份标准成品**：
1. `<标题>_教师解析版.pdf`
2. `<标题>_学生讲义版.pdf`
3. `<标题>_完整工程.zip`（含 `tex_core/`、`engine/`、`figures/` 全部 `.ggb` 与 TikZ、`source/`、`pdf/`、`audit/`）
4. `<标题>_一题一图.zip`（300 DPI 白底无答案学生版单题 PNG 卡片集，等宽留白，可直接用于 PPT / 视频剪辑 / 题库录入）
