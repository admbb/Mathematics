import json
from pathlib import Path
from typing import Callable
from engine.html_common import build_shared_head, load_palette
from engine.typography import HIGH_RISK_SC_CHARS


def build_font_probe_html(base_dir: Path, all_chars: set[str], palette_mode: str = "mode_a") -> str:
    pal = load_palette(base_dir, palette_mode)
    head = build_shared_head(base_dir, "SC 字形与数学上下标探针校验图")
    high_risk = " ".join(HIGH_RISK_SC_CHARS)
    lesson_sample = "".join(sorted(c for c in all_chars if ord(c) >= 0x4E00))
    return f"""{head}
<body style="width: 1920px; height: 1400px; background: {pal['paper']}; padding: 48px 64px;">
  <div style="font-size: 38px; font-weight: 600; color: {pal['primary']}; margin-bottom: 24px;">
    简体中文字形与数学上下标探针校验图（SC / zh-CN）
  </div>
  <div style="border-top: 1px solid {pal['gridgray']}; padding-top: 20px; margin-bottom: 28px;">
    <div style="font-size: 26px; font-weight: 500; color: {pal['primary']}; margin-bottom: 12px;">
      1. 高危地区差异汉字探针（单字 96 px，重点核验“与、骨、直、真、复、海、道、次、令、角、关”）
    </div>
    <div id="probe-high-risk" lang="zh-CN" style="font-size: 96px; font-weight: 400; color: {pal['geo']}; line-height: 1.25; letter-spacing: 0.04em;">
      {high_risk}
    </div>
  </div>
  <div style="border-top: 1px solid {pal['gridgray']}; padding-top: 20px; margin-bottom: 28px;">
    <div style="font-size: 26px; font-weight: 500; color: {pal['primary']}; margin-bottom: 12px;">
      2. 本系列全部出现汉字覆盖探针
    </div>
    <div id="probe-lesson-chars" lang="zh-CN" style="font-size: 34px; font-weight: 400; color: {pal['geo']}; line-height: 1.45; word-break: break-all;">
      {lesson_sample}
    </div>
  </div>
  <div style="border-top: 1px solid {pal['gridgray']}; padding-top: 20px;">
    <div style="font-size: 26px; font-weight: 500; color: {pal['primary']}; margin-bottom: 16px;">
      3. 数学上下标与中西混排探针
    </div>
    <div id="probe-formulas" style="font-size: 40px; color: {pal['geo']}; margin-bottom: 18px;"></div>
    <div id="probe-inline" style="font-size: 30px; color: {pal['shadegray']}; line-height: 1.45;"></div>
  </div>
  <script>
    const pf = document.getElementById("probe-formulas");
    pf.innerHTML = katex.renderToString(
      "a_{{5}},\\; x_{{0}},\\; A_{{1}},\\; S_{{n}},\\; v_{{\\mathrm{{max}}}},\\; S_{{\\text{{总}}}},\\; \\left(\\dfrac{{d_{{1}}}}{{d_{{2}}}}\\right)_{{\\max}}",
      {{ displayMode: true, throwOnError: true }}
    );
    renderMixedText(
      document.getElementById("probe-inline"),
      "规范简体字形与行内数学混排探针：已知 $a_{{1}}=1$，点 $P_{{0}}(x_{{0}}, y_{{0}})$ 到直线 $l_{{1}}$ 的距离为 $d_{{1}}$。"
    );
  </script>
</body>
</html>
"""


def default_cover_hero_svg(cx: float, cy: float, scale: float, pal: dict) -> str:
    """Placeholder clean geometric diagram for starter smoke-testing.
    Replace with a problem-specific SVG builder in your topic module."""
    r = 2.0 * scale
    return "\n".join([
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{pal["hlblue"]}" fill-opacity="0.10" stroke="{pal["primary"]}" stroke-width="2.6"/>',
        f'<line x1="{cx - r * 1.25:.1f}" y1="{cy:.1f}" x2="{cx + r * 1.25:.1f}" y2="{cy:.1f}" stroke="{pal["shadegray"]}" stroke-width="1.6" stroke-dasharray="6,5"/>',
        f'<line x1="{cx:.1f}" y1="{cy - r * 1.25:.1f}" x2="{cx:.1f}" y2="{cy + r * 1.25:.1f}" stroke="{pal["shadegray"]}" stroke-width="1.6" stroke-dasharray="6,5"/>',
        f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx + r * 0.707:.1f}" y2="{cy - r * 0.707:.1f}" stroke="{pal["auxred"]}" stroke-width="2.4"/>',
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.5" fill="{pal["primary"]}"/>',
        f'<circle cx="{cx + r * 0.707:.1f}" cy="{cy - r * 0.707:.1f}" r="5.0" fill="{pal["auxred"]}"/>',
    ])


def build_cover_html(
    base_dir: Path,
    lesson: dict,
    ratio: str,
    hero_svg_fn: Callable[[float, float, float, dict], str] | None = None,
    palette_mode: str = "mode_a",
) -> str:
    pal = load_palette(base_dir, palette_mode)
    covers = lesson["covers"]
    head = build_shared_head(base_dir, f"{covers['title']} ({ratio})")
    title_js = json.dumps(covers["title"], ensure_ascii=False)
    sub_js = json.dumps(covers.get("subtitle_hint", ""), ensure_ascii=False)
    hero_js = json.dumps(covers.get("hero_latex", ""), ensure_ascii=False)
    footer_js = json.dumps(covers.get("footer_line", ""), ensure_ascii=False)
    bullets_js = json.dumps(covers.get("bullets_16x9", []), ensure_ascii=False)
    svg_builder = hero_svg_fn or default_cover_hero_svg

    if ratio == "16:9":
        w, h = 1920, 1080
        geo_svg = svg_builder(480, 505, 76.0, pal)
        body = f"""
<body style="width: {w}px; height: {h}px; background: {pal['paper']}; position: relative; overflow: hidden;">
  <div id="cover-title" lang="zh-CN" style="position: absolute; top: 68px; left: 96px; right: 96px; text-align: center; font-size: 54px; font-weight: 600; color: {pal['primary']}; line-height: 1.25;"></div>
  <svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="position: absolute; inset: 0;">
    {geo_svg}
  </svg>
  <div style="position: absolute; top: 235px; left: 920px; width: 904px;">
    <div style="font-size: 32px; font-weight: 600; color: {pal['primary']}; margin-bottom: 22px;">核心思路</div>
    <div id="cover-bullets" style="font-size: 26px; color: {pal['geo']}; line-height: 1.65;"></div>
    <div id="cover-hero" style="margin-top: 28px; font-size: 34px; color: {pal['primary']}; text-align: center;"></div>
  </div>
  <div style="position: absolute; bottom: 170px; left: 224px; right: 224px; border-top: 1px solid {pal['gridgray']};"></div>
  <div id="cover-footer" lang="zh-CN" style="position: absolute; bottom: 105px; left: 96px; right: 96px; text-align: center; font-size: 28px; color: {pal['shadegray']};"></div>
  <script>
    document.getElementById("cover-title").textContent = {title_js};
    const bEl = document.getElementById("cover-bullets");
    {bullets_js}.forEach(line => {{
      const d = document.createElement("div");
      d.style.marginBottom = "16px";
      renderMixedText(d, line);
      bEl.appendChild(d);
    }});
    const heroTex = {hero_js};
    if (heroTex) {{
      document.getElementById("cover-hero").innerHTML = katex.renderToString(heroTex, {{ displayMode: true, throwOnError: true }});
    }}
    renderMixedText(document.getElementById("cover-footer"), {footer_js});
  </script>
</body>"""
    elif ratio == "4:3":
        w, h = 1600, 1200
        geo_svg = svg_builder(800, 520, 72.0, pal)
        body = f"""
<body style="width: {w}px; height: {h}px; background: {pal['paper']}; position: relative; overflow: hidden;">
  <div id="cover-title" lang="zh-CN" style="position: absolute; top: 64px; left: 88px; right: 88px; text-align: center; font-size: 54px; font-weight: 600; color: {pal['primary']}; line-height: 1.25;"></div>
  <div id="cover-sub" lang="zh-CN" style="position: absolute; top: 152px; left: 88px; right: 88px; text-align: center; font-size: 29px; color: {pal['shadegray']};"></div>
  <svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="position: absolute; inset: 0;">
    {geo_svg}
  </svg>
  <div id="cover-hero" style="position: absolute; top: 825px; left: 120px; right: 120px; text-align: center; font-size: 38px; color: {pal['geo']};"></div>
  <div style="position: absolute; bottom: 164px; left: 192px; right: 192px; border-top: 1px solid {pal['gridgray']};"></div>
  <div id="cover-footer" lang="zh-CN" style="position: absolute; bottom: 100px; left: 88px; right: 88px; text-align: center; font-size: 28px; color: {pal['shadegray']};"></div>
  <script>
    document.getElementById("cover-title").textContent = {title_js};
    renderMixedText(document.getElementById("cover-sub"), {sub_js});
    const heroTex = {hero_js};
    if (heroTex) {{
      document.getElementById("cover-hero").innerHTML = katex.renderToString(heroTex, {{ displayMode: true, throwOnError: true }});
    }}
    renderMixedText(document.getElementById("cover-footer"), {footer_js});
  </script>
</body>"""
    else:  # 3:4
        w, h = 1200, 1600
        geo_svg = svg_builder(600, 700, 82.0, pal)
        lines_3x4 = covers.get("title_3x4_lines") or [covers["title"]]
        title_html_3x4 = "<br>".join(lines_3x4)
        body = f"""
<body style="width: {w}px; height: {h}px; background: {pal['paper']}; position: relative; overflow: hidden;">
  <div id="cover-title" lang="zh-CN" style="position: absolute; top: 100px; left: 76px; right: 76px; text-align: center; font-size: 56px; font-weight: 600; color: {pal['primary']}; line-height: 1.32;">{title_html_3x4}</div>
  <div id="cover-sub" lang="zh-CN" style="position: absolute; top: 278px; left: 76px; right: 76px; text-align: center; font-size: 28px; color: {pal['shadegray']};"></div>
  <svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="position: absolute; inset: 0;">
    {geo_svg}
  </svg>
  <div id="cover-hero" style="position: absolute; top: 1085px; left: 64px; right: 64px; text-align: center; font-size: 34px; color: {pal['geo']};"></div>
  <div style="position: absolute; bottom: 220px; left: 156px; right: 156px; border-top: 1px solid {pal['gridgray']};"></div>
  <div id="cover-footer" lang="zh-CN" style="position: absolute; bottom: 142px; left: 76px; right: 76px; text-align: center; font-size: 28px; color: {pal['shadegray']};"></div>
  <script>
    renderMixedText(document.getElementById("cover-sub"), {sub_js});
    const heroTex = {hero_js};
    if (heroTex) {{
      document.getElementById("cover-hero").innerHTML = katex.renderToString(heroTex, {{ displayMode: true, throwOnError: true }});
    }}
    renderMixedText(document.getElementById("cover-footer"), {footer_js});
  </script>
</body>"""
    return f"{head}\n{body}\n</html>"
