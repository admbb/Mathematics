# 教师版分步图

### 教师版多图拆解与视觉逻辑（V2.3 硬约束）

1. 按未经删减的综合图判定。关键辅助线构造达到 2 步、独立小问达到 2 个、分类分支达到 2 个、交点数或标签数超过 7、辅助圆达到 2 个，任一触发即拆成 2–4 张教师分步图。包括双解、上下界、临界相切与方程求解。学生原图单列，不计入张数。多个关键模型或方案对比同样拆解。
2. 每幅只完成一个推理动作，保持原图朝向、点名和单位。当前新增辅助线、目标角或线段用 focus 主色实线。仍有用的前序辅助线改用 aux 浅色虚线。隐藏未出场或已用完的点名、线与圆。分类分支相互独立，不能沿用另一分支的辅助构造。
3. 2、3 幅严格单行，4 幅固定两行两列，按从左到右、从上到下阅读。图组不可分页。每图正下方第一行写步骤序号与动作标题，第二行写一句核心推导公式，分数上下排。空间不足时调整题图坐标单位、缩短标题或整组移至宽版区域，不挤四图一行，不压缩字形。
4. 点名用透明背景，禁用白底晕、描边或遮线色块。先沿可见邻接射线最大空白扇区的角平分线放置，E(D_{1})、P_{\max} 等多字符标签加大偏移。再放大检查标签外框与弧线、斜边、角标、相邻文字。必要时改锚点或重排构图。圆弧处须考虑切向，不能只按线段方向判断。
5. 新项目逐题填写 gallery_plan.json。actions、parts、cases、intersections、labels、aux_circles 分别为以上六项计数。steps 按顺序列图号 id、动作 title、纯数学表达式 formula。无须拆图时 steps 留空。分步图在 figure_plan.json 中设 edition 为 teacher。题源在分析后插入 \input{mg-gallery-B3}，替换为实际题号。运行工作流生成图组，逐题核查计数与实际画面。不以自动检查代替数学复核。

## 复现样张

在工作区运行以下命令，目标目录须为新目录。

    python3 templates/tests/gallery_demo.py work/panels
    python3 engine/workflow.py check work/panels
    python3 engine/export_problem_cards.py --lecture-dir work/panels --title 图组审稿 --only T4 --cards-edition both --dpi 120

示例以同一三角形展示三种版式。查看 work/panels/gallery_plan.json 和 figures/。不要把同题三排当成正式试卷。手工编译前可运行 python3 -c "from pathlib import Path; from engine.gallery import generate; from engine.figure_audit import plan; p=Path('work/panels'); generate(p, plan(p))"。

## 接入现有工程

新建 gallery_plan.json 时须覆盖全部题号。只给 steps 非空的题插入图组。为保留旧项目可编译性，缺少清单时沿用旧排版，不能据此认定已完成 V2.3 检查。引擎按所填的拆图条件检查图数、教师版归属、焦点样式、标题和公式，检查常规点名写法的数量。图源用显式 \draw[focus]，旧构造用 \draw[aux]。每图一个文件，避免在图中套用二次变换。审阅图形时检查虚线是否仍有必要，检查未来对象和无关分支是否隐藏。

常规直线模型用 engine/figure_checks.py 的 label_position(name, text, points, edges)，只传当前可见线段并在交点处分段。弧线、重合点、曲线和复杂标签需要人工确认，动态生成器可设置 manual_position 为 true 并指定 pos。旧 mgLabelHalo 样式名仅保留透明兼容定义。网格或阴影上的说明文字按 [终审细则](07_final_checks.md) 使用 mgHalo，点名继续透明。
