# 新题模板与三比例封面开发指南

成品只写数学内容，不添加制作口号、自评或验算声明。标题、图注、坐标、公式、字幕和答案中的变量下标统一由 LaTeX 或 KaTeX 排在主体右下角。数字用 `a_{1}`，变量用 `S_{n}`，简体中文用正体 `V_{\text{水}}`、`S_{\text{底面积}}`。上下标并存写作 `x_{i}^{2}`。禁止平排、手动偏移和 Unicode 下标。

只绘制已经开始的步骤。顶部进度、连接箭头、推导、图形、辅助线、点名、读数和字幕按同一分镜时间出现。已讲步骤可弱化，当前步骤突出，未讲内容完全隐藏，不画浅灰预告、空框、编号、虚影或末尾箭头。跳转、回退和换章时按当前时刻重建，清除后续内容。 复用 `renderFormula` 与 `renderMixedText`，公式字段写 TeX，混排文字用 `$…# 新题模板与三比例封面开发指南 标明公式。

本工作目录已将 V 1.5 规范中所有**不变的出版级框架**封装完毕，换新题时只需定制**与本题数学模型直接相关的两部分**：
1. **左栏动态数学图形**（SVG + KaTeX 同步点位覆盖层 + 实时数值仪表盘）；
2. **三比例封面纯净主图 SVG**（`16:9`、`4:3`、`3:4` 共享同一坐标映射函数）。

---

## 一、画布坐标系与安全区速查（1920 × 1080）

| 区域 | 坐标/尺寸 | 说明 |
| :--- | :--- | :--- |
| 顶部主标题 | `top: 42px; left/right: 96px` | `46px` SemiBold 600，居中 |
| 顶部 Stepper 胶囊条 | `top: 108px; height: 38px` | 横向居中，仅当前步与已完成步，箭头只连接可见步骤 |
| 左栏标题 | `left: 96px; top: 168px` | `28px` SemiBold 600 |
| 左栏实时数值仪表盘 | `right: 990px; top: 162px` | `22px` KaTeX 读数（动点/扫描步显示） |
| 左栏图形区（SVG + 标签层） | `left: 96px; top: 212px; width: 840px; height: 650px` | 严格等比 `scale_x == scale_y` |
| 右栏标题 | `left: 976px; top: 168px` | `28px` SemiBold 600 |
| 右栏累计推导链 | `left: 976px; top: 214px; width: 848px; max-height: 658px` | 严禁越过 `y = 882px` 底部分割线 |
| 底部分割线 | `top: 882px; width: 1468px; centered` | `1px solid gridgray` |
| 底部同步字幕 | `top: 896px; left/right: 120px` | `25px`，居中，最多 2 行 |
| 底部方法提炼 | `top: 968px; left/right: 120px` | `24px`，章节最后一步平滑淡入 |

---

## 二、左栏 SVG + KaTeX 覆盖层最佳实践

### 1. 等比例坐标映射
在 `renderLeftVisual(modeIdx, sceneIdx, localT, stepT)` 中始终使用统一等比映射：
```javascript
function toScreen(mx, my, ox, oy, scale) {
  return [ox + mx * scale, oy - my * scale];
}
```
### 2. 图形点位与标注 100% 使用 KaTeX 覆盖层
不要用 SVG `<text>` 直接硬写带下标的数学符号（如 `d1`、`T2`）；改用内置辅助函数 `addMathLabel(overlay, x, y, tex, color, fontSize)`：
```javascript
addMathLabel(overlay, px + 14, py - 24, "P", PAL.auxred, 24);
addMathLabel(overlay, d1x, d1y, "d_{1}", PAL.hlblue, 22);
```
这样图形上的点位字母、上下标与右栏公式 100% 共享同一套 KaTeX 衬线数学字体。

### 3. 标准几何语义标记辅助函数（已在 `lesson_canvas_starter.py` 内置）
- `svgRightAngle(ax, ay, vx, vy, bx, by, size, color)`：在顶点 `V` 绘制标准直角符号；
- `svgAngleArc(vx, vy, r, startRad, endRad, color, fillOpacity)`：绘制规范圆弧/扇形角标记；
- `svgArrowLine(x1, y1, x2, y2, color, width)`：绘制向量箭头或坐标轴箭头；
- `smoothstep(t)`：标准缓动函数 `t * t * (3 - 2 * t)`。

---

## 三、三比例独立封面注入规范

在 `templates/cover_base.py` 中，`build_cover_html(base_dir, lesson, ratio, hero_svg_fn=...)` 已锁死三种比例的独立排版：
- **`16:9`（1920 × 1080）**：左核心主图（中心 `(480, 505)`）+ 右核心思路列表与目标式；
- **`4:3`（1600 × 1200）**：居中主标题 + 居中副题 + 居中纯净主图（中心 `(800, 520)`）+ 核心目标式 + 底部导语；
- **`3:4`（1200 × 1600）**：顶部折行大标题 + 居中大尺度主图（中心 `(600, 700)`）+ 核心目标式 + 底部导语。

你只需实现一个无副作用的 `hero_svg_fn(cx, cy, scale, pal) -> str`，即可零变形生成全部三张封面。

---

## 四、色彩模式切换

在 `lessons/series.json` 顶层设置：
- `"palette_mode": "mode_a"` — 默认 9 色教材克制语义色板（推荐，区分目标量/动点/角度/辅助构造极直观，且灰度打印清晰）；
- `"palette_mode": "mode_b"` — 6 阶黑白灰纯印刷色板（当用户指定纯黑白风格时启用）。
