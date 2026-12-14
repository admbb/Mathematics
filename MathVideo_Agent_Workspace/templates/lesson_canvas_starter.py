import json
from pathlib import Path
from engine.html_common import build_shared_head, load_palette


def build_lesson_canvas_html(base_dir: Path, lesson: dict, palette_mode: str = "mode_a") -> str:
    """
    V 1.5 通用双栏教学画布骨架（模板 B / D 通用基座）。
    已内置：
      - 顶部主标题（top: 42px）
      - 顶部脉络进度胶囊导航条 Stepper（top: 108px）
      - 左栏动态 SVG + KaTeX 同步覆盖层 + 实时数值仪表盘（top: 162px）
      - 右栏累计推导链（自动适应 3~5 步字号与间距，防压线 y = 882）
      - 底部分割线（y = 882）+ 同步字幕（y = 896）+ 方法提炼（y = 968）

    为新题目定制时，只需复制本文件为 templates/<topic>.py，
    并替换 JS 中的 `renderLeftVisual(modeIdx, sceneIdx, localT, stepT)` 函数即可。
    """
    pal = load_palette(base_dir, palette_mode)
    head = build_shared_head(base_dir, lesson.get("title", "MathVideo Lesson"))
    lesson_json = json.dumps(lesson, ensure_ascii=False)
    pal_json = json.dumps(pal, ensure_ascii=False)

    return f"""{head}
<style>
  body {{
    width: 1920px;
    height: 1080px;
    position: relative;
    background: {pal['paper']};
    overflow: hidden;
  }}
  #main-title {{
    position: absolute;
    left: 96px; right: 96px; top: 42px;
    text-align: center;
    font-size: 46px; font-weight: 600;
    color: {pal['primary']};
    line-height: 1.2;
  }}
  #stepper-bar {{
    position: absolute;
    left: 96px; right: 96px; top: 108px;
    height: 38px;
    display: flex; align-items: center; justify-content: center; gap: 10px;
  }}
  .step-pill {{
    padding: 5px 14px;
    border: 1.4px solid {pal['gridgray']};
    font-size: 19px; font-weight: 400;
    color: {pal['shadegray']};
    background: {pal['paper']};
    white-space: nowrap;
  }}
  .step-pill.done {{
    border-color: {pal['hlgreen']};
    color: {pal['hlgreen']};
    background: {pal['hlgreen']}0F;
  }}
  .step-pill.active {{
    border-color: {pal['primary']};
    color: {pal['primary']};
    font-weight: 600;
    background: {pal['hlblue']}14;
  }}
  .step-arrow {{
    font-size: 18px;
    color: {pal['gridgray']};
  }}
  #left-title {{
    position: absolute; left: 96px; top: 168px;
    font-size: 28px; font-weight: 600; color: {pal['primary']};
  }}
  #live-hud {{
    position: absolute; right: 990px; top: 162px;
    padding: 5px 14px;
    border: 1px solid {pal['gridgray']};
    background: {pal['hlblue']}0A;
    font-size: 22px; color: {pal['primary']};
    display: none;
  }}
  #left-stage {{
    position: absolute; left: 96px; top: 212px;
    width: 840px; height: 650px;
  }}
  #geo-svg {{
    position: absolute; inset: 0; width: 840px; height: 650px;
  }}
  #geo-labels {{
    position: absolute; inset: 0; pointer-events: none;
  }}
  .geo-lbl {{
    position: absolute;
    transform: translate(-50%, -50%);
    white-space: nowrap;
  }}
  #right-title {{
    position: absolute; left: 976px; top: 168px;
    font-size: 28px; font-weight: 600; color: {pal['primary']};
  }}
  #derivation-chain {{
    position: absolute; left: 976px; top: 214px;
    width: 848px; max-height: 658px;
    display: flex; flex-direction: column; gap: 10px;
  }}
  .step-card {{
    padding: 8px 14px;
    border-left: 2px solid {pal['gridgray']};
    background: transparent;
  }}
  .step-card.active {{
    padding: 10px 16px;
    border-left: 3.5px solid {pal['hlblue']};
    background: {pal['hlblue']}0A;
  }}
  .step-card-tag {{
    font-size: 16px; color: {pal['shadegray']}; margin-bottom: 3px;
  }}
  .step-card.active .step-card-tag {{
    font-size: 19px; font-weight: 600; color: {pal['hlblue']}; margin-bottom: 6px;
  }}
  .step-card-formula {{
    color: {pal['shadegray']}; line-height: 1.28;
  }}
  .step-card.active .step-card-formula {{
    color: {pal['geo']}; line-height: 1.32;
  }}
  .step-card-note {{
    margin-top: 6px; font-size: 20px; color: {pal['shadegray']}; line-height: 1.35;
  }}
  #conclusion-box {{
    margin-top: 6px;
    padding: 10px 18px;
    border: 1.6px solid {pal['primary']};
    text-align: center;
    font-size: 25px; color: {pal['primary']};
    display: none;
  }}
  #bottom-divider {{
    position: absolute; left: 50%; transform: translateX(-50%);
    top: 882px; width: 1468px; height: 1px;
    background: {pal['gridgray']};
  }}
  #caption-line {{
    position: absolute; left: 120px; right: 120px; top: 896px;
    text-align: center; font-size: 25px; font-weight: 400;
    color: {pal['shadegray']}; line-height: 1.45;
  }}
  #summary-line {{
    position: absolute; left: 120px; right: 120px; top: 968px;
    text-align: center; font-size: 24px; font-weight: 400;
    color: {pal['shadegray']}; line-height: 1.4;
    opacity: 0;
  }}
</style>
<body>
  <div id="main-title" lang="zh-CN"></div>
  <div id="stepper-bar"></div>
  <div id="left-title" lang="zh-CN"></div>
  <div id="live-hud"></div>
  <div id="left-stage">
    <svg id="geo-svg" viewBox="0 0 840 650"></svg>
    <div id="geo-labels"></div>
  </div>
  <div id="right-title" lang="zh-CN"></div>
  <div id="derivation-chain"></div>
  <div id="bottom-divider"></div>
  <div id="caption-line"></div>
  <div id="summary-line"></div>

<script>
const LESSON = {lesson_json};
const PAL = {pal_json};

function smoothstep(t) {{
  t = Math.max(0.0, Math.min(1.0, t));
  return t * t * (3.0 - 2.0 * t);
}}

function toScreen(mx, my, ox, oy, scale) {{
  return [ox + mx * scale, oy - my * scale];
}}

function addMathLabel(overlay, x, y, tex, color, fontSize = 23) {{
  const el = document.createElement("div");
  el.className = "geo-lbl";
  el.style.left = `${{x}}px`;
  el.style.top = `${{y}}px`;
  el.style.color = color;
  el.style.fontSize = `${{fontSize}}px`;
  el.innerHTML = renderFormula(tex, {{ displayMode: false, throwOnError: true }});
  overlay.appendChild(el);
}}

function svgRightAngle(ax, ay, vx, vy, bx, by, size, color) {{
  const d1 = Math.hypot(ax - vx, ay - vy) || 1;
  const d2 = Math.hypot(bx - vx, by - vy) || 1;
  const u1x = (ax - vx) / d1 * size, u1y = (ay - vy) / d1 * size;
  const u2x = (bx - vx) / d2 * size, u2y = (by - vy) / d2 * size;
  const p1x = vx + u1x, p1y = vy + u1y;
  const p2x = vx + u1x + u2x, p2y = vy + u1y + u2y;
  const p3x = vx + u2x, p3y = vy + u2y;
  return `<polyline points="${{p1x.toFixed(1)}},${{p1y.toFixed(1)}} ${{p2x.toFixed(1)}},${{p2y.toFixed(1)}} ${{p3x.toFixed(1)}},${{p3y.toFixed(1)}}" fill="none" stroke="${{color}}" stroke-width="1.6"/>`;
}}

function renderStepper(scenes, activeIdx) {{
  const bar = document.getElementById("stepper-bar");
  bar.innerHTML = "";
  scenes.slice(0, activeIdx + 1).forEach((sc, idx) => {{
    const pill = document.createElement("div");
    pill.className = "step-pill" + (idx < activeIdx ? " done" : " active");
    renderMixedText(pill, sc.step_label || `${{idx + 1}}. 步骤`);
    bar.appendChild(pill);
    if (idx < activeIdx) {{
      const arr = document.createElement("span");
      arr.className = "step-arrow";
      arr.textContent = "→";
      bar.appendChild(arr);
    }}
  }});
}}

function renderDerivationChain(chapter, activeIdx, stepT) {{
  const chain = document.getElementById("derivation-chain");
  chain.innerHTML = "";
  const totalSteps = chapter.scenes.length;
  const isCompact = totalSteps >= 5;
  const activeFont = isCompact ? "24px" : "25px";
  const pastFont = isCompact ? "18.5px" : "20px";

  for (let i = 0; i <= activeIdx; i++) {{
    const sc = chapter.scenes[i];
    const isActive = (i === activeIdx);
    const card = document.createElement("div");
    card.className = "step-card" + (isActive ? " active" : "");
    if (isActive) {{
      card.style.opacity = String(smoothstep(Math.min(1, stepT / 0.12)));
    }}

    const tag = document.createElement("div");
    tag.className = "step-card-tag";
    renderMixedText(tag, sc.step_label || `${{i + 1}}.`);
    card.appendChild(tag);

    (sc.formulas || []).forEach((fm) => {{
      const fDiv = document.createElement("div");
      fDiv.className = "step-card-formula";
      fDiv.style.fontSize = isActive ? activeFont : pastFont;
      fDiv.innerHTML = renderFormula(fm.tex, {{ displayMode: false, throwOnError: true }});
      card.appendChild(fDiv);
      if (isActive && fm.note) {{
        const nDiv = document.createElement("div");
        nDiv.className = "step-card-note";
        renderMixedText(nDiv, fm.note);
        card.appendChild(nDiv);
      }}
    }});
    chain.appendChild(card);
  }}

  if (chapter.conclusion_latex && activeIdx === totalSteps - 1 && stepT >= 0.35) {{
    const box = document.createElement("div");
    box.id = "conclusion-box";
    box.style.display = "block";
    box.style.opacity = String(smoothstep(Math.max(0, (stepT - 0.35) / 0.25)));
    box.innerHTML = renderFormula(chapter.conclusion_latex, {{ displayMode: false, throwOnError: true }});
    chain.appendChild(box);
  }}
}}

// === TODO: 换题时替换下方函数，实现本题左栏动态 SVG + KaTeX 覆盖层 + 实时数值仪表盘 ===
function renderLeftVisual(modeIdx, sceneIdx, localT, stepT) {{
  const svg = document.getElementById("geo-svg");
  const overlay = document.getElementById("geo-labels");
  const hud = document.getElementById("live-hud");
  overlay.innerHTML = "";

  const ox = 420, oy = 335, scale = 110;
  const theta = (modeIdx === -1 && sceneIdx === 1) ? (0.3 + 2.2 * smoothstep(stepT)) : 0.78;
  const [Ox, Oy] = toScreen(0, 0, ox, oy, scale);
  const [Px, Py] = toScreen(2 * Math.cos(theta), 2 * Math.sin(theta), ox, oy, scale);
  const [Hx, Hy] = toScreen(2 * Math.cos(theta), 0, ox, oy, scale);

  const showFoot = modeIdx >= 0 || sceneIdx >= 2;
  svg.innerHTML = [
    `<line x1="60" y1="${{Oy}}" x2="780" y2="${{Oy}}" stroke="${{PAL.gridgray}}" stroke-width="1.5"/>`,
    `<line x1="${{Ox}}" y1="40" x2="${{Ox}}" y2="610" stroke="${{PAL.gridgray}}" stroke-width="1.5"/>`,
    `<circle cx="${{Ox}}" cy="${{Oy}}" r="${{2 * scale}}" fill="${{PAL.hlblue}}" fill-opacity="0.08" stroke="${{PAL.primary}}" stroke-width="2.4"/>`,
    `<line x1="${{Ox}}" y1="${{Oy}}" x2="${{Px}}" y2="${{Py}}" stroke="${{PAL.auxred}}" stroke-width="2.4"/>`,
    ...(showFoot ? [`<line x1="${{Px}}" y1="${{Py}}" x2="${{Hx}}" y2="${{Hy}}" stroke="${{PAL.hlblue}}" stroke-width="2.2" stroke-dasharray="5,4"/>`,
    svgRightAngle(Px, Py, Hx, Hy, Ox, Oy, 12, PAL.hlblue)] : []),
    `<circle cx="${{Ox}}" cy="${{Oy}}" r="4.5" fill="${{PAL.primary}}"/>`,
    `<circle cx="${{Px}}" cy="${{Py}}" r="5.5" fill="${{PAL.auxred}}"/>`
  ].join("\\n");

  addMathLabel(overlay, Ox - 18, Oy + 20, "O", PAL.primary, 24);
  addMathLabel(overlay, Px + 18, Py - 18, "P", PAL.auxred, 24);
  if (showFoot) addMathLabel(overlay, Hx, Hy + 22, "H", PAL.hlblue, 22);

  if (modeIdx === -1 && sceneIdx === 1) {{
    hud.style.display = "block";
    const deg = (theta * 180 / Math.PI).toFixed(1);
    hud.innerHTML = renderFormula(String.raw`\\theta = ${{deg}}^{{\\circ}},\\; y_{{P}} = ${{(2 * Math.sin(theta)).toFixed(2)}}`, {{ displayMode: false, throwOnError: true }});
  }} else {{
    hud.style.display = "none";
  }}
}}

function renderFrame(modeIdx, t) {{
  const chapter = (modeIdx === -1) ? LESSON.intro : LESSON.methods[modeIdx];
  renderMixedText(document.getElementById("main-title"), chapter.video_title);
  renderMixedText(document.getElementById("left-title"), chapter.left_title || "几何示意图");
  renderMixedText(document.getElementById("right-title"), chapter.right_title || "脉络推导链");

  const scenes = chapter.scenes;
  // Always reconstruct the visible prefix, including after a seek or a gap.
  let activeIdx = -1;
  while (activeIdx + 1 < scenes.length && scenes[activeIdx + 1].start <= t) activeIdx++;
  if (activeIdx < 0) {{
    for (const id of ["stepper-bar", "derivation-chain", "caption-line", "summary-line",
                      "geo-labels", "live-hud"]) document.getElementById(id).replaceChildren();
    document.querySelector("#geo-svg").replaceChildren();
    document.getElementById("live-hud").style.display = "none";
    return;
  }}
  const sc = scenes[activeIdx];
  const localT = Math.min(t - sc.start, sc.duration);
  const stepT = localT / sc.duration;

  renderStepper(scenes, activeIdx);
  renderDerivationChain(chapter, activeIdx, stepT);
  renderLeftVisual(modeIdx, activeIdx, localT, stepT);
  renderMixedText(document.getElementById("caption-line"), t < sc.start + sc.duration ? sc.caption : "");

  const sumEl = document.getElementById("summary-line");
  if (chapter.summary && activeIdx === scenes.length - 1 && stepT >= 0.4) {{
    renderMixedText(sumEl, "方法提炼：" + chapter.summary);
    sumEl.style.opacity = String(smoothstep(Math.max(0, (stepT - 0.4) / 0.25)));
  }} else {{
    sumEl.replaceChildren();
    sumEl.style.opacity = "0";
  }}
}}
</script>
</body>
</html>
"""
