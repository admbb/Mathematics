# 图形检查与交接

## 从审稿到发布

在工作区根目录复制 templates/new_exam_starter 为 work/demo。工程名用字母、数字、短横线或下划线。将题目、答案检查、图形计划、题号索引与验算脚本一起替换。只在可信工作区执行构建脚本。

    python3 engine/workflow.py status work/demo
    python3 engine/workflow.py check work/demo

check 重建本工程的静态图，强制验算，调用 LuaLaTeX 和 Poppler 完成双版终审。审稿时只需 [按题生成预览](04_review_and_audit.md)。在 audit/report.json 查看 review.geometry 和 review.sizes。结合 previews/ 逐图放大检查。不能用自动通过代替看图。检查后把 problem_index.csv 的 labels 填为“通过”或“无需配图”，保留其他列和行序。修改图源或题意时先把对应行恢复为“待核”，重验并重新看图。

    python3 engine/workflow.py release work/demo --title "圆单元后测"

默认仅输出一个含双版、工程、白底学生题卡的 ZIP。可加 --cards-edition both --cards-bg transparent。发布前检查版本、计划与实际图数列、待核标签以及题卡数量。同名总包默认不覆盖。明确要求同版本修订才加 --force，新包通过校验后原子替换。已配置原图的题需按 [终审细则](07_final_checks.md) 核对并登记。仅改 labels 不影响编译审计，其他台账变化须重跑 check。旧模板没有 labels、计划图数或几何计划时不自动获得这些检查，需补齐后使用。

## 先验算后排图

每图一条 figure_plan.json 记录，直接参照 [样例](../templates/new_exam_starter/figure_plan.json)。file 相对项目目录，edition 为 teacher、both 或 student，width_cm、height_cm 为包含标签的允许宽高区间。正文用 \mgFigure{A2-1}{../figures/A2/original.tikz.tex}，每个图号在同版只放一次。不要把该宏包在外层缩放命令里。

- distance A B 4 表示 AB 长 4。midpoint M A B 表示 M 为中点。angle A B C 60 的顶点为 B，单位为度。
- parallel 或 perpendicular 后依次给两条直线的四个点。reflection P Q A B 表示 Q 是 P 关于直线 AB 的对称点。误差限为 0.00001，平行与垂直按归一化叉积与点积检查。
- 生成脚本先调用 verify_points，再写点坐标。审计重读 TikZ 的显式数值坐标与 links 声明的直线段。支持单图文件中的 \coordinate (A) at (0,0); 和 \draw[geo] (A)--(B)--(C)--cycle;。仅适用于同一等比例笛卡尔坐标系。宏生成、坐标变换、圆弧、复杂路径及动态交互必须另行验算。普通 \input 不计入尺寸检查。
- 标签优先放在空白夹角，避开邻近线、圆弧及直角框。分别确认题干已知、图上对象、解答所用数值与可达范围。无图题不凑数。

## 恢复

交接时保留原项目名、work/ 下的源文件、验算脚本、报告、题号索引、图形计划及交接记录。不要把历史发布包或私人素材复制进项目。复用总包时从完整工程中的 math-project/ 运行 status，项目路径直接写子目录名。换字体、依赖或编译环境后重新 check。未确认的改编留在建议单。

## 多卷合包

分卷构建时每卷分别完成 check、原图签收和逐页复核。确认 status 显示审计有效，待核标签、图数差异和待签收列表均为空。将每卷标题设为不同文件名前缀，按 [手动发布](08_manual_build.md) 输出到同一临时目录，最后按原稿顺序合包。

    python3 engine/bundle_release.py --dir release_out --title "第一卷" --title "第二卷" --out "全套_全部成果.zip"
