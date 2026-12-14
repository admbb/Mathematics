# MathSketch 数学教学图解

使用 [V5.1 完整提示词](docs/MathSketch_Prompt_V5.1.md)，在第九节填入题目或直接附题图。可查阅 [V5.0 原稿](archive/MathSketch_Prompt_V5.0.md) 与 [统一生产规范](../数学教材统一生产规范.md)。

| 用途 | 默认配色 | 交付 |
| --- | --- | --- |
| 独立题解 | 九色 | PNG、配套解析 |
| 教材配图 | 九色 | PNG、配套解析、独立 SVG、可编辑源文件 |

## 基础模板

打开 [图解模板](templates/index.html)，编辑 [content.js](templates/content.js) 中的示例数据。在地址末尾加 `?layout=B&theme=print` 即可查看 B 版灰度图。A 为单栏推导，B 为双栏，C 为双问。浏览器打印自动使用灰度。

在本工作区安装好 Python Playwright 与 Chromium 后，运行 `python templates/export.py --layout A --theme color --out output/A.png`。模板引用同级 MathVideo 工作区的离线 KaTeX，单独迁移时需携带该资源及 `engine/math_display.js` 并调整 index.html 中的路径。PNG 导出不包含独立 SVG，教材需要矢量文件时另行制作并核对公式。

## 调用示例

> 按 MathSketch V5.1 为六年级学生绘制独立题解。计算 $2\mkern2mu\dfrac{1}{3}\times\left(\dfrac{3}{7}-\dfrac{1}{14}\right)$，用模板 A 展示通分和约分，保留上下分式。

> 按 MathSketch V5.1 为教材绘制函数 $y=\dfrac{1}{x}$ 的图像，Figure 标识为 fig-inverse-01。用模板 B 标出两支曲线和坐标轴，解释为什么不能跨过 x = 0 连线。
