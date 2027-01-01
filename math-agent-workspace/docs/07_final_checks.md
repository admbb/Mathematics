# V2.4 终审细则

## 先定学段

复制模板里的 project.json，替换为真实学段。仅在年级无法判断时保留 unspecified，并声明未做分级检查。下例适用于五年级上册，裁切范围为演示值。

    {
      "grade_band": "primary_5a",
      "grade_policy": "error",
      "allow_words": [],
      "comparisons": [
        {"id":"F12-1","problem":"F12","original":"originals/F12.png",
         "edition":"student","box":[0.1,0.25,0.6,0.58]}
      ]
    }

primary 开头的项目在源稿里遇到 Rt 直角记号、lcm、gcd、相似、全等或三角函数命令会报告文件位置并阻断。分别改用直角三角形、最小公倍数等已学表述。确需保留原题特殊记号时，经审定才用 warn，未启用小学检查的学段仍须人工核对课程范围。

Python 生成 TeX 用原始字符串，JSON 交给 json.dump 编码。先查源稿控制字符和受损制表符，再对双版 PDF 和卡片 PDF 逐页提取、规范化字符。命令残片阻断，其他连续四字母以上候选记录在 review.words_to_review。核实有意义的英文词才加入 allow_words。图片、路径化文字及被拆散的字母仍须看图。

## 先核原图再写解析

逐图登记原卷已有实线、虚线、阴影闭环、尺寸箭头两端、单位、比例与方向。原图已有 AE 时写“由已知线段 AE”，严禁在解析中写成“连接 AE”或作为新增构造。区别半边与整边，先指明两个端点再计算。每个选项独立核图。

figure_plan.json 的每条图形记录可补充以下字段。

    "solid_links": [["A","E"]],
    "filled_cycles": [["A","C","E"]],
    "dimensions": [["A","M","a"]]

分别匹配显式 \draw[geo] (A)--(E);、\path[fillA] (A)--(C)--(E)--cycle; 和 \mgDimension{A}{M}{a}。尺寸宏的第三项为数学源码。命名坐标应另设距离、比例等数学约束。复杂宏、遮挡、图层顺序、曲线涂色和自定义样式的实际可见效果必须目检。

## 并排核对与签收

1. 每个需要原图比对的题或选项在 comparisons 填一条记录，使用唯一 id、题目 problem 和已脱敏的原图裁片 original。原卷 PDF 可增加 original_page 和 original_box。box 与 original_box 均从页面左上角量起，按左、上、右、下填 0 到 1 的比例。重绘默认使用题首物理页，跨页时加 page。没有原图的纯文字新增示意图不需要伪造参照。
2. 执行 workflow.py check，打开 audit/comparisons 下各 PNG，左原右新。若裁切不完整，修订范围重跑。需要单独重出核对单时运行 python3 engine/visual_diff_sheet.py work/demo。
3. 逐项检查实虚线、涂色、尺寸和点名，确认后运行 python3 engine/visual_diff_sheet.py work/demo --approve F12-1,C6-C，使用真实检查过的编号，再改 problem_index.csv 的 labels。签收只绑定对应图片内容。未经签收不得发布。原始文件不进入总包，教师工程保留并排图，跨设备重跑比对需按原路径恢复原稿。原图本身也要先去除姓名和私人信息。
4. 在最终题卡图像上复查题号、末行、选项和答案显隐。分组题头单独一行，允许同行前置 \mathneedspace{18\baselineskip}。卡片 PDF 检出分组标题即停止导出。

## 网格与统计图

普通点名透明。压在网格或阴影上的说明文字使用 \node[mgHalo]，先绘制网格，再放文字，避开关键交点。统计图在正文调用 \mgChart{标题}{日期}{图例}{坐标系及数据图}，标题、右对齐日期、图例、绘图区分别成行。禁止用同一行坐标手工挤入日期和图例。
