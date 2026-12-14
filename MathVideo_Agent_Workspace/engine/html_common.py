import json
from pathlib import Path


def load_palette(base_dir: Path, mode: str | None = None) -> dict:
    with open(base_dir / "engine" / "palette.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    selected = mode or data.get("default_mode", "mode_a")
    if selected not in data:
        raise ValueError(f"Unknown palette mode: {selected} (expected mode_a or mode_b)")
    return data[selected]


def build_shared_head(base_dir: Path, title: str = "MathVideo") -> str:
    katex_css = (base_dir / "assets" / "katex" / "katex.min.css").resolve().as_uri()
    katex_js = (base_dir / "assets" / "katex" / "katex.min.js").resolve().as_uri()
    font_reg = (base_dir / "fonts" / "NotoSansCJKsc-Regular.otf").resolve().as_uri()
    font_bold = (base_dir / "fonts" / "NotoSansCJKsc-Bold.otf").resolve().as_uri()

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>{title}</title>
<link rel="stylesheet" href="{katex_css}">
<script src="{katex_js}"></script>
<style>
@font-face {{
  font-family: "TextbookSansSC";
  src: url("{font_reg}") format("opentype");
  font-weight: 400;
  font-style: normal;
  font-display: block;
}}
@font-face {{
  font-family: "TextbookSansSC";
  src: url("{font_bold}") format("opentype");
  font-weight: 500;
  font-style: normal;
  font-display: block;
}}
@font-face {{
  font-family: "TextbookSansSC";
  src: url("{font_bold}") format("opentype");
  font-weight: 600;
  font-style: normal;
  font-display: block;
}}
@font-face {{
  font-family: "TextbookSansSC";
  src: url("{font_bold}") format("opentype");
  font-weight: 700;
  font-style: normal;
  font-display: block;
}}

* {{
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}}

:root, html, body, svg, text, tspan {{
  font-family: "TextbookSansSC", "Source Han Sans SC", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif;
  font-language-override: "ZHS";
  font-feature-settings: "locl" 1;
}}

html, body {{
  background: #FFFFFF;
  color: #000000;
  overflow: hidden;
  -webkit-font-smoothing: antialiased;
}}

.katex .text,
.katex .mord.text,
.katex .cjk_fallback {{
  font-family: "TextbookSansSC", "Source Han Sans SC", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif !important;
  font-language-override: "ZHS";
  font-feature-settings: "locl" 1;
}}

.inline-math {{
  display: inline-block;
  margin: 0 0.25em;
  vertical-align: baseline;
}}

.inline-math .katex {{
  font-size: 1.04em;
  line-height: 1;
}}
</style>
<script>
function escapeHtml(str) {{
  return str
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}}

{(base_dir / "engine" / "math_display.js").read_text(encoding="utf-8")}
window.addEventListener("error", e => window.renderFailure = e.message);

async function verifyRuntimeFontsAndDom() {{
  if (window.renderFailure) throw Error(window.renderFailure);
  await document.fonts.ready;
  const chain = document.getElementById("derivation-chain");
  if (chain) {{
    const cards = chain.querySelectorAll(".step-card");
    const pills = document.querySelectorAll("#stepper-bar .step-pill");
    const arrows = document.querySelectorAll("#stepper-bar .step-arrow");
    if (pills.length !== cards.length || arrows.length !== Math.max(0, cards.length - 1))
      throw Error("进度条与可见推导步数不一致");
    for (const node of chain.children) {{
      if (node.getBoundingClientRect().bottom > 882 || node.scrollWidth > node.clientWidth + 1)
        throw Error("推导超出版面，请拆分步骤或将长式分行");
    }}
    for (const [id, limit] of [["caption-line", 968], ["summary-line", 1080], ["stepper-bar", 162]]) {{
      const node = document.getElementById(id);
      if (node && (node.getBoundingClientRect().top + node.scrollHeight > limit ||
                   node.scrollWidth > node.clientWidth + 1))
        throw Error(id + " 超出安全区，请缩短文字或拆分公式");
    }}
  }}
  const loadedSC = [];
  const loadedKatex = [];
  for (const f of document.fonts) {{
    if (f.status === "loaded") {{
      if (f.family.includes("TextbookSansSC")) loadedSC.push(f.weight);
      if (f.family.includes("KaTeX")) loadedKatex.push(f.family);
    }}
  }}
  const bodyText = document.body.innerText || "";
  const hasRawLatex = /\\$|_\\{{/.test(bodyText);
  const hasUnicodeSub = /[\\u2080-\\u209C]/.test(bodyText);
  const hasCircledNum = /[\\u2460-\\u2473]/.test(bodyText);
  return {{
    loadedSC: Array.from(new Set(loadedSC)),
    loadedKatexCount: loadedKatex.length,
    hasRawLatex,
    hasUnicodeSub,
    hasCircledNum
  }};
}}
</script>
</head>
"""
