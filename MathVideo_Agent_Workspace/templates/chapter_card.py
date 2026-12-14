import json
from pathlib import Path
from engine.html_common import build_shared_head, load_palette

CN_NUMS = ["一", "二", "三", "四", "五", "六", "七", "八", "九", "十"]


def _cn_index(idx: int) -> str:
    if 1 <= idx <= len(CN_NUMS):
        return CN_NUMS[idx - 1]
    return str(idx)


def build_transition_card_html(base_dir: Path, method: dict, palette_mode: str = "mode_a") -> str:
    pal = load_palette(base_dir, palette_mode)
    head = build_shared_head(base_dir, f"章节过渡：{method['method_name']}")
    title = f"解法{_cn_index(method['method_index'])}：{method['method_name']}"
    hint = method.get("transition_hint", "")
    return f"""{head}
<body style="width: 1920px; height: 1080px; position: relative; background: {pal['paper']};">
  <div id="card-wrap" style="position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; display: flex; flex-direction: column; align-items: center; justify-content: center; opacity: 0;">
    <div id="method-title" lang="zh-CN" style="font-size: 40px; font-weight: 500; color: {pal['primary']}; line-height: 1.3;">
    </div>
    <div id="hint-line" style="margin-top: 28px; font-size: 26px; font-weight: 400; color: {pal['shadegray']};"></div>
  </div>
  <script>
    renderMixedText(document.getElementById("method-title"), {json.dumps(title, ensure_ascii=False)});
    renderMixedText(document.getElementById("hint-line"), {json.dumps(hint, ensure_ascii=False)});
    function smoothstep(t) {{
      t = Math.max(0.0, Math.min(1.0, t));
      return t * t * (3.0 - 2.0 * t);
    }}
    function renderTransitionFrame(t) {{
      // 0.35s fade-in, 1.80s hold, 0.35s fade-out -> total 2.50s
      let op = 1.0;
      if (t < 0.35) {{
        op = smoothstep(t / 0.35);
      }} else if (t > 2.15) {{
        op = smoothstep((2.50 - t) / 0.35);
      }}
      document.getElementById("card-wrap").style.opacity = String(op);
    }}
  </script>
</body>
</html>
"""


def build_comparison_page_html(base_dir: Path, lesson: dict, palette_mode: str = "mode_a") -> str:
    pal = load_palette(base_dir, palette_mode)
    head = build_shared_head(base_dir, "多解法脉络对比提炼")
    rows = lesson.get("overall_comparison", [])
    rows_json = json.dumps(rows, ensure_ascii=False)
    summary = lesson.get("overall_summary", "")
    compact = len(rows) >= 5
    cell_pad = "13px 18px" if compact else "18px 22px"
    cell_font = "21px" if compact else "24px"
    th_font = "23px" if compact else "26px"

    return f"""{head}
<body style="width: 1920px; height: 1080px; position: relative; background: {pal['paper']};">
  <div id="comparison-title" lang="zh-CN" style="position: absolute; left: 96px; right: 96px; top: 60px; text-align: center; font-size: 46px; font-weight: 600; color: {pal['primary']}; line-height: 1.25;">
  </div>

  <div style="position: absolute; left: 112px; right: 112px; top: 152px;">
    <table style="width: 100%; border-collapse: collapse; background: {pal['paper']};">
      <thead>
        <tr>
          <th lang="zh-CN" style="border: 1px solid {pal['gridgray']}; padding: {cell_pad}; font-size: {th_font}; font-weight: 500; color: {pal['primary']}; text-align: left; width: 22%;">解法</th>
          <th lang="zh-CN" style="border: 1px solid {pal['gridgray']}; padding: {cell_pad}; font-size: {th_font}; font-weight: 500; color: {pal['primary']}; text-align: left; width: 28%;">核心切入点</th>
          <th lang="zh-CN" style="border: 1px solid {pal['gridgray']}; padding: {cell_pad}; font-size: {th_font}; font-weight: 500; color: {pal['primary']}; text-align: left; width: 24%;">关键构造/工具</th>
          <th lang="zh-CN" style="border: 1px solid {pal['gridgray']}; padding: {cell_pad}; font-size: {th_font}; font-weight: 500; color: {pal['primary']}; text-align: left; width: 26%;">适用题型特征</th>
        </tr>
      </thead>
      <tbody id="cmp-body"></tbody>
    </table>
  </div>

  <div style="position: absolute; left: 50%; transform: translateX(-50%); top: 882px; width: 1468px; height: 1px; background: {pal['gridgray']};"></div>
  <div id="overall-summary" style="position: absolute; left: 140px; right: 140px; top: 916px; text-align: center; font-size: 26px; font-weight: 400; color: {pal['shadegray']}; line-height: 1.45;"></div>

  <script>
    renderMixedText(document.getElementById("comparison-title"), {json.dumps(lesson.get("comparison_title", "解法对比"), ensure_ascii=False)});
    const ROWS = {rows_json};
    const tbody = document.getElementById("cmp-body");
    for (const r of ROWS) {{
      const tr = document.createElement("tr");
      for (const key of ["method_name", "entry_point", "key_tool", "best_for"]) {{
        const td = document.createElement("td");
        td.style.border = "1px solid {pal['gridgray']}";
        td.style.padding = "{cell_pad}";
        td.style.fontSize = "{cell_font}";
        td.style.fontWeight = "400";
        td.style.color = key === "method_name" ? "{pal['primary']}" : "{pal['geo']}";
        td.style.lineHeight = "1.38";
        renderMixedText(td, r[key]);
        tr.appendChild(td);
      }}
      tbody.appendChild(tr);
    }}
    renderMixedText(document.getElementById("overall-summary"), "方法提炼：" + {json.dumps(summary, ensure_ascii=False)});
  </script>
</body>
</html>
"""
