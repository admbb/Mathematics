# 按题审稿与终审

在工作区根目录操作。复制试卷模板到 work/demo，替换样例题和配置。正式构建命令见 [README](../README.md)。

## 先审题再改编

填写工程中的《教研优化建议单》。多题改编与扩图集中审定，保留未获批的原文。按 [AGENTS](../AGENTS.md) 记录每题模型、图数、图源与方向检查。不要把建议、未定稿或教师图放进学生文件。

在 source/content.tex 用以下两行引用一题。题号使用唯一稳定的短标识。保持单独一行的输入语句，图源引用仍相对 source/ 解析。

    % ---------- B3 ----------
    \input{../problems/B3.tex}

在 problems/B3.tex 题首写 \par\noindent\problemid{B3}B3，前者记录物理页，后者是可见题号。每题仅写一次。原题号与内部 ID 不同时，student_guard.json 可增设 "printed_ids": {"B3": "3."}，使用 PDF 提取后的实际题号和标点，保留卷面编号。旧式内联题块仍可用。教师结构依次采用 analysis、teacheronly 内的分步图、solution、remark。题图和已知条件共用。教师新增构造必须隔离。

## 只生成关键题预览

    python3 work/demo/build_figures.py --only B3,B4
    python3 engine/export_problem_cards.py --lecture-dir work/demo --title 测验 --only B3,B4 --cards-edition both --dpi 120 --out-dir review_out

绘图只填写有 figures/<题号>/build.py 的题号。题卡按标记精确匹配，沿用全卷顺序和序号。审稿 ZIP 文件名带“审稿”，不得当成整卷发布。试跑模板可选 A2。题卡不反映最终分页。

## 终审

运行 audit_build.py --verify。确认 pdftotext、pdffonts、pdftoppm 均可执行。student_guard.json 的 forbidden 填全卷禁用片段，answers 按题号列出学生题干和选项中不会出现的答案片段。整数 14 不匹配 114。若正确值出现在选项中，用“故选B”等上下文特征。不要直接扫描单字母或重复出现的常数。

双版编译后按实际输出页写入 problem_index.csv 的 student_page、teacher_page，保留以 problem_id 对应的其他列。旧稿无标记时仅对唯一命中页回填，歧义时加 \problemid。--verify 下未定位页会阻断发布。页码为 PDF 中从 1 开始的题首物理页。学生版文本命中禁用词、答案特征或无法可靠分题时，检查 audit/report.json 的 review。修改题目、配置或索引后重跑审计。PDF 文本抽取无法覆盖图片、曲线字、分式顺序、书签及所有隐藏信息，逐页看图并复查实际学生题卡。

## TikZ 和 LaTeX 复查

- \mgRightAngle{A}{B}{C} 的三个参数均为已定义的命名坐标，顶点 B 放中间。先求交点再命名，不能直接传坐标表达式。
- \textwithfig 的参数内部不留空行，分段用显式 \par 并检查渲染高度。题目跨页时把长解答移到图文框之外。
- 在成品尺寸检查圆弧内侧、斜边、锐角、直角框与点名。先移锚点或扩大画布，再酌加 mgLabelHalo。白底不能盖掉切点、短线段或角标。对照原图检查基准边朝向、点序和单位。
