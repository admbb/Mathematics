# 实战踩坑避雷清单与视觉/编译终审 Checklist（V2.0）

本清单汇总了在真实 LuaLaTeX 容器环境下重构多套中小学数学讲义与试卷（弦图、将军饮马、巧填图中数、小升初经典题等）全流程中遇到并已彻底修复的 **20 条工程陷阱**，供后续 Agent 零失误复用。

---

## 一、LaTeX、宏包与绘图避坑清单（必须遵守）

| # | 踩坑现象 | 根本原因 | 已固化的标准解决方案 |
| :--- | :--- | :--- | :--- |
| 1 | `File 'ctex.sty' / 'lastpage.sty' / 'enumitem.sty' not found` | 精简 Linux/TeX 容器通常不含中文大宏包与部分可选包 | 使用 `babel` 显式配置 Noto CJK 字体；用 `\AtEndDocument{\label{mathlayout:LastPage}}` 替代 `lastpage`；用轻量 `\mathneedspace` 替代 `needspace` |
| 2 | `File 'multirow.sty' / 'tcolorbox.sty' / 'framed.sty' not found` | 精简容器同样常缺省高级表格/框线包 | 仅依赖 `tex_core/` 已验证的轻量宏包（`booktabs`、`tikz`、`xcolor`、`xparse`、`tabularx`、`geometry`、`fancyhdr`），禁止引入非标宏包 |
| 3 | `Command \mathsection / \mathgroup already defined` | 两者均为 LaTeX2e / NFSS 内置核心命令 | 栏目统一用 `\lecturesection`，大题分组统一用 `\questiongroup` |
| 4 | `\chinese{...}` 报错未定义 | `\chinese` 属于 `ctex` 宏包 | 在 `mathquestions.sty` 中内置纯 LaTeX 映射 `\mathzhnum{<counter>}` |
| 5 | 国标 `\geqslant` / 斜体 `\parallel` 不生效 | `unicode-math` 会在 `\AtBeginDocument` 重新覆盖这些符号 | 在 `mathfonts.sty` 中将重定义包裹在 `\AtBeginDocument{...}` 内 |
| 6 | `Command \bfseries invalid in math mode` | `\fillin` 被用在 `$...$` 数学模式内部时调用了文本加粗 | `\fillin` 内部用 `\ifmmode` 分支，数学模式与文本模式双兼容 |
| 7 | 教师版无答案习题填空坍缩成极短 `_` | 传入空参数 `\fillin{}` 时未走固定宽度盒 | `\fillin` 先判 `\if\relax\detokenize{#2}\relax`，空参数时双版均输出标准 `\makebox[#1]{}` 下划线 |
| 8 | `Unused global option(s): [10.5pt]` 或 `[edition=...]` | `article` 仅支持 `10pt/11pt/12pt`；多余 `\DeclareOption*` 会透传未知选项 | `mathexam.cls` 默认 `fontsize=10pt`，仅调用 `\ProcessKeyvalOptions*` 不透传给 `article` |
| 9 | `\fourchoices` 出现 `Overfull \hbox (20.0pt too wide)` | `tabularx{\linewidth}` 前缺少 `\noindent`，叠加上了 `2em` 首行缩进 | 在 `\fourchoices` 三个布局分支的 `\begin{tabularx}` 前均加 `\noindent` |
| 10 | **学生版每页顶部凭空空出约 3.2 cm 空白** | `solution` 环境学生版留白使用了带星号的 `\vspace*{#1}`，换页时不会被丢弃 | 改用不带星号的 `\par\vspace{#1}`，换页处自动吞掉多余留白 |
| 11 | `stepgallery` 在页首额外下移或图注与图被分页拆开 | `\begin{center}` 带弹性间距且不防跨页 | `mathlayout.sty` v1.1 已改为不拆页 `minipage` + `\centering`，严禁再用 `center` 环境 |
| 12 | `textwithfig` 左栏题干比右图矮 8pt | `\exampletitle` 在 `minipage` 顶部仍输出了 `\vspace{8pt}` | 加入 `\if@minipage\else\par\vspace{8pt}...\fi`，左栏首行与右图顶部精准齐平 |
| 13 | `\mgRightAngle` 直角画歪、标错角或报坐标解析错误 | 参数顺序错误，或直接传入了裸坐标 `(x,y)` | 牢记 `\mgRightAngle{P1}{Vertex}{P2}` 的**直角顶点在中间参数**，且三个参数必须为已定义的**命名 TikZ 坐标**（禁止裸 `(0,0)`） |
| 14 | `missing_chars > 0`（如 `\blacktriangle` U+25B4、`\square`） | `Latin Modern Math` 缺少部分实心/空心几何特殊符号字形 | 定义新运算或图形占位符一律用轻量内联 TikZ 矢量小图标宏（如 `\symtri`、`\symsq`、`\symcir`、`\symdot`），确保 `missing_chars == 0` |
| 15 | 长串数字序列 `Overfull \hbox`（如 `2、3、4、5、6、7、11、14`） | LuaLaTeX 对连续无空格中文顿号或超长单段 `$...$` 无法自动断行 | 改用带空格的逗号 `$2, 3, 4, 5, 6, 7, 11, 14$` 或在中文标点后适当加入空格 / `\allowbreak` |
| 16 | 在 `content.tex` 中直接使用 `\ifmath@teacher` 报错 | `@` 在正文中非字母字符 | 凡使用 `\ifmath@teacher` 切换图文内容处，必须用 `\makeatletter ... \makeatother` 包裹 |
| 17 | 同一题的 `(2)` 子问上方多出一条题间分隔线 | 普通 `\textwithfig` 默认触发 `\mg@probsep` | 同一大题的第 2 个及后续带图子问，统一使用带星号的 `\textwithfig*` |
| 18 | 立体几何（楼梯、立方体、圆台等）投影歪斜或遮挡错乱 | 凭肉眼手写二维偏移坐标 | 在 Python 中用精确三维轴测投影矩阵（如等轴测 / 斜二测）计算全部 3D 顶点，按画家算法从后往前绘制面与棱 |
| 19 | 「一题一图」切分错位、漏题或丢失自定义宏 | 缺少统一题目标记或未继承自定义宏定义 | 每道独立例题/习题前统一写 `% ---------- <题号> ----------`；使用 `engine/export_problem_cards.py` 自动继承 `student.tex` 与 `content.tex` 顶部自定义宏 |
| 20 | 「一题一图」出现多余分隔线、留白过长或宽度参差不齐 | 未重置 `\mg@firstprobtrue` 或未把 `solution` 留白归零 | `export_problem_cards.py` 已内置每页 `\makeatletter\global\mg@firstprobtrue\makeatother`、`\RenewDocumentEnvironment{solution}{O{0pt} +b}{}{}` 与全套卡片统一等宽裁切 |

---

## 二、交付前必检终审 Checklist

### A. 数学正确性（不可跳过）
- [ ] 全卷每道例题与课后习题均已通过独立 Python 脚本验算，答案与原稿逐一核对无误
- [ ] 如原稿存在印刷错误或错答，已在解析中写明正确推导并在交付说明中列出勘误

### B. 编译与程序审计（`audit/report.json`）
- [ ] `student` 与 `teacher` 均经 2 遍 LuaLaTeX 编译且退出码为 `0`
- [ ] `overfull_hbox_count == 0` 且 `overfull_vbox_count == 0`
- [ ] `undefined_refs == 0`、`missing_chars == 0`、`unused_options == 0`
- [ ] `all_fonts_embedded == true`（`pdffonts` 无未嵌入字体）
- [ ] `templates/tests/test_gaokao_sample.tex` 回归测试零警告通过（若修改过 `tex_core/`）

### C. 逐页视觉复核（`previews/` PNG 看图）
- [ ] **首页（第 1 页）**：抬头仅含主标题与双线分隔，无冗余副标题/广告语；若含教法指导，完整留在第 1 页无孤行跨页
- [ ] **题解视觉分层**：题干（深藏青实心胶囊 + 满宽纯黑正文）与解析（缩进浅底分析框 + 翠绿徽章墨灰正文 + 暖琥珀评注框）一眼区分，不拥挤
- [ ] **中后页页首**：学生版与教师版任意换页顶部均紧贴页眉线自然起排，无 3cm 大块空白
- [ ] **视觉统一性**：学生版与教师版颜色、字体、图注、线宽、页眉页脚完全一致
- [ ] **分步图清晰度**：每道例题分步图无顶点标签压线、无重叠、同对象跨步同色、立体投影严谨
- [ ] **习题填空**：空白下划线长度整齐，数学公式与单位间距舒适

### D. 默认四件套与「一题一图」复核
- [ ] 已齐全生成 4 份成品：`教师解析版.pdf`、`学生讲义版.pdf`、`完整工程.zip`、`一题一图.zip`
- [ ] 抽检 `一题一图.zip` 内的 PNG 卡片：300 DPI 清晰、纯白背景、无页眉页脚、无答案与解析泄露、无文字或图形被裁切、全套卡片宽度统一
