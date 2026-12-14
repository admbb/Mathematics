# MathVideo Agent Workspace（V 1.5 教材出版级数学教学动画工作目录）

本地工作区遵循[统一生产规范](../数学教材统一生产规范.md)。在课件数据中用 palette_mode 统一控制视频、章节卡和三比例封面。默认 mode_a 为彩色，mode_b 为灰度。新模板的浅底也需由当前色板与透明度生成。

本工作目录是一套**开箱即用、可直接交给任意 AI Agent（Claude Code / Codex / Cursor / Gemini 等）**的教材出版级数学教学动画视频生产框架，内置完整渲染引擎、本地离线 KaTeX、简体中文（SC）字形锁死校验、双色板配置、通用教学画布骨架、三比例独立封面模板与模块化分步 CLI。

---

## 1. 快速开始（人类使用）

### 第一步：安装依赖与环境体检
确保本机已安装 Python 3.10+、FFmpeg/FFprobe 与 Chromium，然后运行：

```bash
pip install -r requirements.txt
playwright install chromium
python3 scripts/verify_env.py
```

若 `verify_env.py` 全部显示 `PASS`，说明字体、KaTeX、Playwright 与 FFmpeg 均已就绪。

### 第二步：将本目录交给 AI Agent 并发送题目
在 AI Agent 中打开本工作目录，直接发给它类似下面的指令即可：

> 请阅读 `AGENTS.md` 与 `docs/MathVideo_Prompt_V1.5.md`，为下面这道数学题制作教材出版级教学动画视频（含审题脉络开篇、三比例封面、多解法分章视频与干净交付压缩包）：
>
> 【题目】：……
> 【指定解法顺序 / 特殊要求】：……（可选）

---

## 2. 目录结构说明

```text
MathVideo_Agent_Workspace/
├── AGENTS.md                         # AI Agent 自动读取的总控执行指南
├── README.md                         # 人类快速上手手册
├── main.py                           # 模块化分步主控 CLI（preview/covers/intro/m1..mN/concat/pack）
├── requirements.txt                  # Python 依赖清单
├── docs/
│   ├── MathVideo_Prompt_V1.5.md      # V 1.5 完整教材出版级规范（16 章全本）
│   ├── AGENT_WORKFLOW_GUIDE.md       # Agent 10 步端到端实战 SOP 与避坑手册
│   └── TEMPLATE_DEVELOPMENT_GUIDE.md # 新题模板与三比例封面开发手册
├── engine/
│   ├── palette.json                  # 模式 A（9 色语义色板）+ 模式 B（黑白灰六阶）
│   ├── typography.py                 # 独立 SC 简体字体抽取与 fontTools cmap 0 缺失校验
│   ├── html_common.py                # 共享 <head>、SC CSS 锁定、KaTeX 混排与 DOM 泄漏检查
│   ├── encoder.py                    # FFmpeg 30fps H.264 管道编码、无损 concat 与 SRT 字幕
│   └── validator.py                  # 字符采集、封面尺寸校验、FFprobe 校验与干净 zip 打包
├── templates/
│   ├── chapter_card.py               # 2.5s 纯白章节过渡卡 + 自适应多解法对比总结页
│   ├── cover_base.py                 # 16:9 / 4:3 / 3:4 独立重排教材封面 + SC 字形探针图
│   └── lesson_canvas_starter.py      # 通用 V 1.5 双栏教学画布骨架（含 Stepper/累计推导链/实时仪表盘）
├── assets/katex/                     # 本地离线 KaTeX（零外网依赖）
├── lessons/
│   └── series.template.json          # V 1.5 标准脚本结构模板（含可运行最小示例）
├── scripts/
│   ├── verify_env.py                 # 一键环境与 SC 字体体检脚本
│   └── pack_deliverable.py           # 独立干净打包脚本
├── fonts/                            # 运行时自动抽取本地独立 SC 字体（打包自动剔除）
└── output/                           # 成品视频、封面、字幕、校验报告与解析输出目录
```

---

## 3. 常用 CLI 命令速查

```bash
python3 scripts/verify_env.py          # 环境体检
python3 main.py --step preview         # 1. 导出关键帧/终帧/封面/对比表静态预检图（必先目视审查）
python3 main.py --step covers          # 2. 渲染字形探针图 + 16:9 / 4:3 / 3:4 三比例独立封面
python3 main.py --step intro           # 3. 渲染审题与破题脉络开篇（intro.mp4）
python3 main.py --step m1              # 4. 逐个渲染解法一（支持 m1, m2, ..., m10 动态匹配）
python3 main.py --step concat          # 5. 自动补齐过渡卡并无缝拼接完整合集 lesson.mp4
python3 main.py --step pack            # 6. 生成剔除字体二进制与临时文件的干净交付 zip
python3 main.py --step all             # 一键全量执行（建议仅用于短题；多解法推荐分步执行）
```
