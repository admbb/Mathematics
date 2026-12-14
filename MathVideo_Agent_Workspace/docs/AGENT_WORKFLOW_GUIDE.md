# MathVideo Agent 端到端实战操作手册（SOP & 避坑指南）

成品只写数学内容，不添加制作口号、自评或验算声明。标题、图注、坐标、公式、字幕和答案中的变量下标统一由 LaTeX 或 KaTeX 排在主体右下角。数字用 `a_{1}`，变量用 `S_{n}`，简体中文用正体 `V_{\text{水}}`、`S_{\text{底面积}}`。上下标并存写作 `x_{i}^{2}`。禁止平排、手动偏移和 Unicode 下标。

预检时逐张检查 `prev_*_step*.png`，第 k 步应有 k 个步骤标签和 k−1 条连接箭头。退回前一步时确认后续图形、文字与结论均消失。

本手册面向执行制作任务的 AI Agent，将 `MathVideo_Prompt_V1.5.md` 拆解为可直接落地的工程步骤与高频排雷清单。

---

## 一、10 步标准作业流程（SOP）

### Step 1：审题、解法规划与 Python 双重验算
1. 仔细提取题干已知条件、目标结论、目标学段与用户指定的解法顺序/禁用约束。
2. 编写一个临时验证脚本（如 `python3 - << 'EOF'`），对**每一种解法**执行解析推演与高精度数值采样（例如在动点参数区间采样 10,000 点求极值），核实：
   - 所有解法得出的中间特征量与最终答案完全一致（误差 `< 1e-10`）；
   - 极值点、切点、去绝对值符号方向、单调区间均有严格数学证明，无“图形直观显然”跳步；
   - 纯初中几何法中严禁混入高中三角函数或解析斜率。

### Step 2：编写 `lessons/series.json`
1. 复制 `lessons/series.template.json` 为 `lessons/series.json`。
2. 确认字段完整性：
   - `style_version`: `"1.5"`，`palette_mode`: `"mode_a"`（默认 9 色语义色板）或 `"mode_b"`（纯黑白灰六阶）；
   - `covers`：`title`、`title_3x4_lines`（3:4 竖版推荐折行）、`subtitle_hint`、`hero_latex`、`bullets_16x9`（克制列出各法 1 行定位），不使用 `footer_line`；
   - `intro`：3 步审题开篇（每步 `6.0 s`，总计 `18.0 s`），含基础量定位、动点实时数值观察、多解法全局脉络总览；
   - `methods`：每种解法 3–5 步（每步 `9.0–11.0 s`），每步含精炼 `step_label`（如 `"1. 建系定标"`，禁止使用 `①②③` 特殊圈码）、`formulas`（每条含 `tex` 与一行 `note`）、`caption`（同步字幕）；
   - `overall_comparison` 与 `overall_summary`：四列对比表与全题总结。

### Step 3：定制本题主画布模板与封面主图
1. 复制 `templates/lesson_canvas_starter.py` 为 `templates/<topic>.py`，仅替换左栏动态 SVG + KaTeX 标注覆盖层 + 实时仪表盘函数（其余顶部标题、Stepper、右栏累计推导链、底部分割线与同步字幕均已锁死合规）。
2. 为 `templates/cover_base.py` 编写本题纯净主图 SVG 生成函数 `build_topic_cover_svg(cx, cy, scale, palette)`（严禁剧透未证结论或堆砌辅助线，严格保持 `scale_x == scale_y`）。
3. 在 `main.py` 中注册本题画布函数与封面主图函数。

### Step 4：四重预检与 `--step preview` 目视审查（绝对不可跳过）
执行：
```bash
python3 main.py --step preview
```
该命令会在几秒内自动完成：
1. 独立 SC 简体字体提取与 `fontTools` cmap 0 缺失检查；
2. Playwright 运行时 `document.fonts` 与 DOM 零泄漏检查（`hasRawLatex === false`、`hasUnicodeSub === false`、`throwOnError: true`）；
3. 在 `output/_tmp_html/` 导出关键过程帧、终帧、16:9 封面与对比表 PNG。

**【强制动作】**：用图像查看工具逐张检查 `output/_tmp_html/prev_*.png`，重点排查：
- [ ] 左栏几何点位字母、垂足直角符号、角度弧线、线段长度标注无互相遮挡；
- [ ] 右栏累计推导链 + 最终结论框底部严格位于底部分割线 `y = 882 px` 之上（至少留 `12 px` 净空）；
- [ ] 底部字幕若含分式，行高不与下方 `y = 968 px` 的「方法提炼」碰撞；
- [ ] 公式内无转义丢失（例如 `\lambda` 误成 `lambda`、`\vec` 误成退格控制符）。

### Step 5：模块化分步渲染与拼接
审查全部通过后，分批执行以彻底杜绝长耗时超时：
```bash
python3 main.py --step covers
python3 main.py --step intro
python3 main.py --step m1
python3 main.py --step m2
# ... 按实际解法数依次运行 m3, m4 ...
python3 main.py --step concat
```
同时编写 `output/explanation.md`（完整教材分节图文解析，含严密证明闭环与多解法对比表）。

### Step 6：核验与干净打包
1. 查看 `output/font_probe_sc.png`，确认“与”字顶平不出头且高危汉字 100% 为大陆规范简体字形。
2. 检查 `output/validation.json`，确保所有封面尺寸、`cmap_checks` 与所有 MP4 的 FFprobe 校验均为 `"PASS"`。
3. 运行 `python3 main.py --step pack` 生成剔除 `fonts/`、`__pycache__/`、`_tmp_html/` 的干净交付 `.zip`。

---

## 二、高频工程避坑清单（血泪经验总结）

1. **Python f-string / JS 模板字面量中的 LaTeX 反斜杠陷阱**
   - 凡是直接写在 Python f-string 里的 JS 字符串（如 `katex.renderToString("\\dfrac{a}{b}")`），在 Python 中必须双写反斜杠 `\\\\dfrac`，或优先将所有公式放进 `lessons/series.json` 并通过 `json.dumps(..., ensure_ascii=False)` 注入 HTML，从根源杜绝反斜杠被 Python 或 JS 吞掉！
2. **右栏 5 步累计推导链垂直溢出（压线 `y = 882`）**
   - 3–4 步解法当前步公式可用 `26–28 px`；5 步解法当前步公式锁定 `24 px`、前序步公式 `18.5–19.5 px`、卡片间距 `8–10 px`，并保证前序步折叠掉 `note` 注释，只保留精简步骤标签与核心公式。
3. **字幕行内 `\dfrac` 撑高撞击下方「方法提炼」**
   - 主体推导区与结论框统一用 `\dfrac{a}{b}`；底部 `y = 896` 同步字幕如果同时含高大括号与分式，优先改用紧凑行内 `\frac{a}{b}`，确保不与 `y = 968` 碰撞。
4. **多解法增删与局部返工**
   - 修改某一种解法（如 `m1`）后，无需重跑其他未改解法！只需：`--step preview` → 目视确认 → `--step m1` → `--step concat`（`concat` 会自动补齐任何缺失的章节过渡卡 `_tmp_trans_k.mp4`）。
5. **打包体积膨胀**
   - `NotoSansCJKsc-*.otf` 单文件约 15–20 MB，严禁打进交付 zip！始终使用 `main.py --step pack` 或 `scripts/pack_deliverable.py`，自动排除 `fonts/` 二进制并保留 `engine/typography.py` 的运行时自动抽取能力。
