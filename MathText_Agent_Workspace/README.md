# MathText 教材正文工作区

使用 [V1.1 完整提示词](docs/MathText_Prompt_V1.1.md) 编写或修订教材。可直接提供主题、读者和已有章节。未指定版本时采用自学版。保留 [V1.0 原稿](archive/MathText_Prompt_V1.0.md) 供比对。

## 从一节教材开始

> 为已学过等比数列定义、尚未学习极限的高中生编写《等比数列的有限求和》。从四项和引出错位相减，解释公比为 1 时为什么要另算。给一道含参例题和两道迁移练习，答案放在节末。规划配图和动画。

| 资料 | 用法 |
| --- | --- |
| [章节任务单](templates/章节任务单.md) | 按需填写学段、目标、已有内容和交付范围 |
| [图解与视频交接示例](templates/resources.example.json) | 同一份求和证明对应两项资源，供编辑交接 |
| [审校记录](templates/审校记录.md) | 记录检查依据、结果与修订范围 |
| [统一生产规范](../数学教材统一生产规范.md) | 查阅各组件分工、色彩与验收标准 |

## 编写第一节

复制 [chapter 目录](templates/chapter/) 到新任务中，保留同目录内的 mgpalette.tex。编辑 [正文](templates/chapter/content.tex)、[教师提示](templates/chapter/teacher.tex) 与[练习解答](templates/chapter/solutions.tex)。起始内容为等比求和示例。

在 [main.tex](templates/chapter/main.tex) 中选择 BookEdition 和 BookTheme。学生版 student 保留例题，隐藏练习解答。自学版 selfstudy 附解答。教师版 teacher 另附教学提示。默认 selfstudy 和 color，灰度输出用 print。

在副本目录运行以下命令，将 selfstudy 换成所选版本名。每次换版使用不同文件名，避免覆盖上一版。

~~~powershell
xelatex -halt-on-error -jobname=selfstudy-color main.tex
xelatex -halt-on-error -jobname=selfstudy-color main.tex
~~~

需要 XeLaTeX、ctexbook、unicode-math 等宏包。优先思源宋体、思源黑体及 STIX Two Math，缺少时依次尝试 Noto CJK SC、Fandol 和对应的 Latin Modern Math。正式交付前记录实际字体并复核分页、公式、引用与字形。外部彩色图片需提供灰度版本。

## V1.1 修订摘要

保留原稿 24 章、六种正文模板和三种读者版本。补充任务选择、反例论证、参数分支、练习与目标对应关系，修复 Markdown 数学分隔符。统一规范 V1.1 增加彩色与灰度双主题及 XeLaTeX 起始工程。
