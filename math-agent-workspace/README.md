# 数学讲义与试卷 LaTeX + GeoGebra 分步图重构工作区（Agent Turnkey Kit V2.4）

本地工作区遵循[统一生产规范](../数学教材统一生产规范.md)。从 [双版模板](templates/new_lecture_starter/source/) 起稿，student.tex 与 teacher.tex 默认均为 theme=color，灰度打印时两份均设为 theme=print。共享基础色由 tex_core/styles/mgpalette.tex 提供，独立打包时需保留。几何脚本的 --styles-dir 使用 tex_core/styles，默认读取 engine/palette.json。

## V2.4 工作入口

[终审细则与项目配置](docs/07_final_checks.md) 包含学段、源码与成品残片检查、原图核对单、图形契约和题卡边界。Gemini 使用当前精简入口和同版工作区，旧版长提示词只供历史项目追溯。

[教师版分步图规范及可编译示例](docs/06_gallery.md) · 2–3 幅单排，4 幅两行两列，点名透明。按题登记拆图阈值与推理动作。

[图形验算、实测尺寸与恢复流程](docs/05_workflow.md) · [项目交接记录](templates/new_exam_starter/交接记录.md)

    python3 engine/workflow.py status work/demo
    python3 engine/workflow.py check work/demo
    # 看图复核并更新 problem_index.csv 的 labels 后执行
    python3 engine/workflow.py release work/demo --title "随堂测验"

以下分步命令供调试与多卷合并使用，不必重复执行。

## V2.4 审稿入口

> 按 math-agent-workspace V2.4 重构，遵守初中学段，先给教研建议单与关键题预览，确认后统一出双版和单总包。

[审稿及页码回填操作](docs/04_review_and_audit.md) · [教研优化建议单](templates/new_exam_starter/教研优化建议单.md)

## 正式试卷与批量发布

按 [执行规则](AGENTS.md#批量重构执行规则) 选择纸张、图源、解析和题卡。安装 SymPy、NumPy、Pillow、LuaLaTeX、指定 Noto CJK 字体与 Poppler。以下示例使用新目录。

    mkdir -p work
    cp -r templates/new_exam_starter work/demo
    python3 work/demo/build_figures.py
    python3 engine/audit_build.py --lecture-dir work/demo --name exam --verify
    python3 engine/package_release.py --lecture-dir work/demo --lecture-name exam --title 随堂测验 --cards-edition both --cards-bg transparent
    python3 engine/bundle_release.py --title 随堂测验 --out 随堂测验_全部成果.zip

审计自动执行项目根目录的 verify_math.py，--verify 要求该文件存在。只在信任的工作副本执行。旧工程发布前需重跑审计以生成新报告。省略题卡参数时保持白底学生卡。

## Gemini 任务模式

[完整版提示词](prompts/讲义与试卷重构_Gemini任务模式_V2.4_统一规范V1.3_完整版.txt) · [GitHub 工作区](https://github.com/admbb/Mathematics/tree/main/math-agent-workspace) · [下载仓库 ZIP](https://github.com/admbb/Mathematics/archive/refs/heads/main.zip)

将[精简提示词](prompts/讲义与试卷重构_Gemini任务模式_V2.4_统一规范V1.3_精简版.txt)和待重构的原稿一起交给 Gemini。允许联网时，可直接从[本工作区](https://github.com/admbb/Mathematics/tree/main/math-agent-workspace)获取模板与引擎。离线时另附工作区 ZIP。Gemini 最终只返回一个教师留存 ZIP，一次解压即可取得双版 PDF、可编辑工程、逐题 PNG 和清单。向学生分发时仅取学生版和无答案卡片。

下文的四件套是中间产物。运行完 package_release.py 后，用同一个标题执行以下命令。多份原稿共用一个发布目录，按顺序重复传入 --title，文件名前缀须唯一。输出文件已存在时请使用新的版本名。

    python3 engine/bundle_release.py --dir release_out --title "第27讲" --out "第27讲_全部成果.zip"

本工作区是一套**开箱即用、可完全复现**的数学教研排版与语义绘图工程套件（V2.4），融合了 **BHCexam 单源双版架构**、**`tex_core/` v1.1 题解强视觉分层样式**、**GeoGebra + TikZ 语义分步图流水线** 以及 **300 DPI「一题一图」单题卡片自动导出引擎**。

将本工作区完整交给任意具备终端、Python 3 与 LuaLaTeX 能力的 AI Agent，只需上传一份中小学数学讲义或试卷 PDF，即可自动完成**全题数学验算 → 零警告双版编译 → 逐页视觉复核 → 默认四件套一键交付**：
1. `<标题>_教师解析版.pdf`（含深度分析、分步彩色图解、规范对齐解答与教学评注）
2. `<标题>_学生讲义版.pdf`（与教师版同源同版式，隐藏解析与答案并预留舒适答题空间）
3. `<标题>_完整工程.zip`（含 `tex_core/`、`engine/`、全部可编辑 `.ggb` 与 TikZ、`source/`、`pdf/`、`audit/`）
4. `<标题>_一题一图.zip`（300 DPI 纯白底、无答案、等宽留白的学生版单题 PNG 卡片集，即拿即用于课件与教学视频）

---

## 目录索引

| 路径 | 职责说明 |
| :--- | :--- |
| `AGENTS.md` | **AI Agent 必读总入口（V2.4）**：按阶段索引执行文档和验收要求 |
| `scripts/verify_env.py` | **一键环境健康自检**：检测 `lualatex`、`pdftoppm`、`pdffonts`、CJK 字体、Python 依赖与核心资产 |
| `prompts/数学讲义_LaTeX与GeoGebra分步图重构提示词.md` | 完整任务提示词（可直接粘贴或附加给任意 AI Agent） |
| `tex_core/classes/mathexam.cls` | 统一文档类（v1.1，支持 `edition=student\|teacher`、`theme=color\|print`、`mode=lecture\|gaokao`） |
| `tex_core/styles/` | 四大核心样式包（v1.1）：`mathfonts.sty`、`mathgeometry.sty`、`mathlayout.sty`（强题解分层 + 自动题间分隔线 + `\textwithfig*`）、`mathquestions.sty`（实心胶囊题号徽章 + 缩进解析区） |
| `engine/mathgeo_pipeline.py` | GeoGebra `.ggb` + TikZ 语义分步图核心求解与五维审计引擎 |
| `engine/audit_build.py` | 通用双版 LuaLaTeX 编译、Overfull/字体嵌入审计与 PNG 预览渲染脚本 |
| `engine/export_problem_cards.py` | **V2.0 新增**：300 DPI 白底无答案学生版「一题一图」自动切分、等宽裁切与 ZIP 打包引擎 |
| `engine/package_release.py` | **V2.0 升级**：一键发布默认四件套（教师版 PDF + 学生版 PDF + 完整工程 ZIP + 一题一图 ZIP） |
| `engine/palette.json` | 语义色彩系统单源 JSON 定义 |
| `docs/` | BHCexam 源码调研报告、几何绘图完整规范、实战避坑（20 条）与视觉/一题一图终审 Checklist |
| `templates/new_lecture_starter/` | 新讲义零起步脚手架（已内置 `booktabs`、舒展行距与 `% ---------- <题号> ----------` 切分标记） |
| `templates/tests/test_gaokao_sample.tex` | 高考试卷题型与选择题真实宽度自动分列回归测试样卷 |
| `examples/lecture26_complete/` | **黄金参考范例**：《第 26 讲 补形法之构造弦图》完整工程（15 个 `.ggb`、60 个分步 TikZ、零警告双版 PDF） |

---

## 快速验证（30 秒跑通全链路）

```bash
# 1. 环境自检
python3 scripts/verify_env.py

# 2. 复现并审计《第 26 讲》双版 PDF（零警告）
python3 engine/audit_build.py \
  --lecture-dir examples/lecture26_complete \
  --name lecture26

# 3. 一键打包默认四件套（含 300 DPI 一题一图 ZIP）
python3 engine/package_release.py \
  --lecture-dir examples/lecture26_complete \
  --lecture-name lecture26 \
  --title "第26讲_补形法之构造弦图" \
  --out-dir release_out
```

编译高考试卷题型回归测试样卷：
```bash
cd templates/tests
TEXINPUTS="../../tex_core/classes:../../tex_core/styles:" lualatex -interaction=nonstopmode test_gaokao_sample.tex
TEXINPUTS="../../tex_core/classes:../../tex_core/styles:" lualatex -interaction=nonstopmode test_gaokao_sample.tex
```

---

## 环境依赖

- **TeX 发行版**：TeX Live（需含 `lualatex`、`unicode-math`、`babel`、`tikz`、`booktabs`、`geometry`、`fancyhdr`、`tabularx`、`xparse`、`kvoptions`；**无需** `ctex`、`enumitem`、`lastpage`、`needspace`、`tcolorbox`、`multirow`）
- **字体**：`Noto Serif CJK SC`、`Noto Sans CJK SC`、`Noto Sans Mono CJK SC`、`Latin Modern Math`
- **Python 3.10+**：`Pillow`、`numpy`、`pypdf`（可选）
- **PDF 工具**：`poppler-utils`（`pdftoppm`、`pdffonts`）
