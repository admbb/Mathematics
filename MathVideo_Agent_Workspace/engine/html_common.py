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

function renderMixedText(container, rawText) {{
  if (!rawText) {{
    container.innerHTML = "";
    return;
  }}
  const parts = rawText.split(/(\\$[^$]+\\$)/g);
  let html = "";
  for (const part of parts) {{
    if (!part) continue;
    if (part.startsWith("$") && part.endsWith("$") && part.length >= 2) {{
      const tex = part.slice(1, -1);
      const rendered = katex.renderToString(tex, {{
        displayMode: false,
        throwOnError: true
      }});
      html += `<span class="inline-math">${{rendered}}</span>`;
    }} else {{
      html += `<span lang="zh-CN">${{escapeHtml(part)}}</span>`;
    }}
  }}
  container.innerHTML = html;
}}

async function verifyRuntimeFontsAndDom() {{
  await document.fonts.ready;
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
