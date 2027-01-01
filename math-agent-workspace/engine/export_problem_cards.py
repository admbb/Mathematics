#!/usr/bin/env python3
"""
通用「一题一图」300 DPI 学生版无答案单题 PNG 卡片批量导出引擎（Math Agent Workspace V2.0）

功能：
  1. 自动解析 lecture_dir/source/content.tex 与 student.tex，提取所有例题与习题块：
     - 优先识别标准注释标记 `% ---------- <题目标签> ----------`
     - 自动兜底识别无注释标记的 `\\exampletitle{...}` / `\\exercisetitle{...}`（含左文右图 `\\textwithfig` 包装及 `\\textwithfig*` 子问合并）
  2. 自动继承 student.tex 与 content.tex 顶部自定义宏（如 \\usepackage{booktabs}、\\linespread、\\newcommand 等）
  3. 生成单次多页学生版卡片源码 cards_student.tex（隐藏页眉页脚与解析、答题留白归零、每题独立起页且重置首题分割线）
  4. 调用 LuaLaTeX 编译 + pdftoppm 300 DPI 渲染 + PIL 统一等宽白底精准裁切（保留舒适留白）
  5. 自动打包输出 `<out_dir>/<title>_一题一图.zip`

用法示例：
  python3 engine/export_problem_cards.py \\
    --lecture-dir work/lecture27 \\
    --title "第27讲_专题名称" \\
    --out-dir release_out \\
    --dpi 300
"""
import argparse
import os
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path
from typing import List, Tuple

from PIL import Image, ImageChops

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent

MARKER_RE = re.compile(r"^\s*%\s*-{5,}\s*(.+?)\s*-{5,}\s*$")
SECTION_BREAK_RE = re.compile(r"^\s*(?:%\s*={5,}|\\lecturesection\b|\\questiongroup\b)")
EX_TITLE_RE = re.compile(r"\\exampletitle\{([^}]+)\}")
EXERCISE_TITLE_RE = re.compile(r"\\exercisetitle\{([^}]+)\}")
PREAMBLE_MACRO_RE = re.compile(
    r"^\s*\\(?:usepackage|linespread|newcommand|renewcommand|providecommand|DeclareMathOperator)\b"
)


def sanitize_filename(label: str) -> str:
    s = label.strip()
    s = re.sub(r"\s+", "_", s)
    s = re.sub(r'[\\/:*?"<>|]+', "_", s)
    s = re.sub(r"_+", "_", s).strip("_")
    return s or "题"


def infer_label_from_block(block: str, idx: int) -> str:
    m = EX_TITLE_RE.search(block)
    if m:
        return sanitize_filename(m.group(1))
    m = EXERCISE_TITLE_RE.search(block)
    if m:
        raw = m.group(1).strip()
        if raw.isdigit():
            return f"习题{raw}"
        return sanitize_filename(raw)
    return f"第{idx}题"


def clean_problem_body(body: str) -> str:
    lines = body.splitlines()
    # Strip trailing structural commands that would cause empty pages
    while lines and (
        not lines[-1].strip()
        or lines[-1].strip().startswith("%")
        or lines[-1].strip() in {r"\clearpage", r"\newpage", r"\pagebreak"}
    ):
        lines.pop()
    while lines and (not lines[0].strip() or lines[0].strip() in {r"\clearpage", r"\newpage"}):
        lines.pop(0)
    # Remove any embedded \clearpage inside a single problem block
    cleaned = [ln for ln in lines if ln.strip() not in {r"\clearpage", r"\newpage"}]
    return "\n".join(cleaned).strip()


def is_problem_start_without_marker(lines: List[str], i: int) -> bool:
    s = lines[i].strip()
    if s.startswith(r"\exampletitle{") or s.startswith(r"\exercisetitle{"):
        return True
    # \textwithfig (not \textwithfig*) followed within next 3 non-empty lines by \exampletitle or \exercisetitle
    if re.match(r"^\\textwithfig(?:\[|\{)", s):
        lookahead = 0
        for j in range(i + 1, min(i + 6, len(lines))):
            sj = lines[j].strip()
            if not sj or sj.startswith("%"):
                continue
            lookahead += 1
            if sj.startswith(r"\exampletitle{") or sj.startswith(r"\exercisetitle{"):
                return True
            if lookahead >= 3:
                break
    return False


def extract_problems(content_text: str) -> Tuple[List[str], List[Tuple[str, str]]]:
    """
    Returns (extra_macros_from_content, [(label, tex_body), ...]).
    Supports both `% ---------- <label> ----------` markers and automatic fallback
    for unmarked `\\exampletitle` / `\\exercisetitle` blocks.
    """
    lines = content_text.splitlines()
    extra_macros: List[str] = []
    problems: List[Tuple[str, str]] = []

    i = 0
    n = len(lines)
    seen_first_problem = False
    cur_label = None
    cur_lines: List[str] = []

    def flush():
        nonlocal cur_label, cur_lines
        if cur_label or cur_lines:
            body = clean_problem_body("\n".join(cur_lines))
            if cur_label and not body:
                raise ValueError(f"Empty problem marker: {cur_label}")
            if body and (cur_label or EX_TITLE_RE.search(body) or EXERCISE_TITLE_RE.search(body)):
                label = sanitize_filename(cur_label) if cur_label else infer_label_from_block(body, len(problems) + 1)
                problems.append((label, body))
        cur_label = None
        cur_lines = []

    while i < n:
        ln = lines[i]
        m_marker = MARKER_RE.match(ln)
        if m_marker:
            flush()
            seen_first_problem = True
            cur_label = m_marker.group(1).strip()
            i += 1
            continue

        clean = re.sub(r"\\(?:mathneedspace|needspace|Needspace)\s*\{(?:[^{}]|\{[^{}]*\})*\}", "", ln)
        group = re.search(r"\\(?:questiongroup|lecturesection)\b", re.split(r"(?<!\\)%", clean)[0])
        if group:
            if clean[:group.start()].strip() and (cur_label or cur_lines):
                cur_lines.append(clean[:group.start()])
            flush()
            i += 1
            continue
        ln = clean
        lines[i] = clean
        if SECTION_BREAK_RE.match(ln):
            flush()
            i += 1
            continue

        if not seen_first_problem and PREAMBLE_MACRO_RE.match(ln):
            extra_macros.append(ln)
            i += 1
            continue

        # Fallback start detection when a new problem appears without a `% ----------` marker
        if is_problem_start_without_marker(lines, i):
            # If cur_lines already has a problem title, start a new problem!
            joined_cur = "\n".join(cur_lines)
            if cur_label is None and cur_lines and (EX_TITLE_RE.search(joined_cur) or EXERCISE_TITLE_RE.search(joined_cur)):
                flush()
                seen_first_problem = True
            elif not cur_lines and cur_label is None:
                seen_first_problem = True
            cur_lines.append(ln)
            i += 1
            continue

        if cur_label is not None or cur_lines:
            cur_lines.append(ln)
        i += 1

    flush()
    return extra_macros, problems


def extract_student_preamble(student_tex: Path) -> List[str]:
    if not student_tex.exists():
        return []
    lines = []
    for ln in student_tex.read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if not s or s.startswith("%"):
            continue
        if s.startswith(r"\documentclass") or s.startswith(r"\begin{document}") or s.startswith(r"\end{document}") or s.startswith(r"\input{"):
            continue
        lines.append(ln)
    return lines


def build_cards_tex(
    problems: List[Tuple[str, str]],
    student_preamble: List[str],
    content_macros: List[str],
    edition="student",
) -> str:
    has_booktabs = any("booktabs" in ln for ln in student_preamble)
    has_linespread = any("linespread" in ln for ln in student_preamble)

    parts = [r"\documentclass[edition=" + edition + ", mode=lecture]{mathexam}"]
    if not has_booktabs:
        parts.append(r"\usepackage{booktabs}")
    if not has_linespread:
        parts.append(r"\linespread{1.24}")
    for ln in student_preamble:
        if ln not in parts:
            parts.append(ln)
    for ln in content_macros:
        if ln not in parts:
            parts.append(ln)

    parts.extend([
        r"\pagestyle{empty}",
        r"\geometry{a4paper, left=16mm, right=16mm, top=14mm, bottom=14mm}",
        *([r"\RenewDocumentEnvironment{solution}{O{0pt} +b}{}{}"] if edition == "student" else []),
        r"\newwrite\cardmap\immediate\openout\cardmap=\jobname.pages",
        "",
        r"\begin{document}",
    ])

    for idx, (label, body) in enumerate(problems, start=1):
        fname = f"{idx:02d}_{label}.png"
        parts.append(f"% === Card {idx}: {fname} ===")
        parts.append(r"\makeatletter\global\mg@firstprobtrue\makeatother")
        parts.append(body)
        parts.append(r"\clearpage\immediate\write\cardmap{\number\numexpr\value{page}-1\relax}")
        parts.append("")

    parts.append(r"\end{document}")
    return "\n".join(parts) + "\n"


def crop_cards_uniform_width(raw_pngs: List[Path], out_pngs: List[Path], dpi: int) -> None:
    scale = dpi / 300.0
    pad_x = max(20, int(round(65 * scale)))
    pad_y = max(20, int(round(55 * scale)))

    bboxes = []
    sizes = []
    for p in raw_pngs:
        im = Image.open(p).convert("RGB")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        diff = ImageChops.difference(im, bg)
        bbox = diff.getbbox()
        bboxes.append(bbox)
        sizes.append(im.size)

    valid_lefts = [b[0] for b in bboxes if b is not None]
    valid_rights = [b[2] for b in bboxes if b is not None]
    if not valid_lefts:
        raise RuntimeError("Rendered card pages appear completely blank.")

    min_x = max(0, min(valid_lefts) - pad_x)
    max_x = min(sizes[0][0], max(valid_rights) + pad_x)

    for src, dst, bbox in zip(raw_pngs, out_pngs, bboxes):
        im = Image.open(src).convert("RGB")
        w, h = im.size
        if bbox is None:
            im.save(dst, "PNG", dpi=(dpi, dpi))
            continue
        top = max(0, bbox[1] - pad_y)
        bottom = min(h, bbox[3] + pad_y)
        cropped = im.crop((min_x, top, min(w, max_x), bottom))
        cropped.save(dst, "PNG", dpi=(dpi, dpi))


def expanded_source(src):
    """Expand only standalone problem inputs, leaving TikZ and other inputs intact."""
    def expand(match):
        path = (src / match[1]).with_suffix(".tex") if not match[1].endswith(".tex") else src / match[1]
        return path.read_text("utf8").strip() + "\n"

    text = (src / "content.tex").read_text("utf8")
    text = re.sub(r"(?m)^[ \t]*\\input\{((?:\.\./)?problems/[^{}\n]+)\}[ \t]*(?:%.*)?$", expand, text)
    return text


def load_problems(src):
    return extract_problems(expanded_source(src))


def select_problems(problems, only):
    if not only:
        return problems
    wanted = {x.strip() for x in only.split(",")}
    result = [p for p in problems if p[0] in wanted]
    if len(result) != len(wanted) or wanted != {p[0] for p in result}:
        raise ValueError(f"Unknown or ambiguous problem selection: {only}")
    return result


def export_problem_cards(lecture_dir, title, out_dir, dpi=300, keep_temp=False,
                         cards_edition="student", cards_bg="white", only=None):
    out_dir.mkdir(parents=True, exist_ok=True)
    suffix = "_审稿_" + sanitize_filename(only) if only else ""
    target = out_dir / f"{title}_一题一图{suffix}.zip"
    editions = ["student", "teacher"] if cards_edition == "both" else ["student"]
    count = 0
    with tempfile.TemporaryDirectory(dir=out_dir) as tmp:
        archive = Path(tmp) / "result.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
            for ed in editions:
                sub = ed if len(editions) > 1 else ""
                count += render_cards(lecture_dir, title, out_dir, dpi, keep_temp, ed, cards_bg, zf, sub, only)
        archive.replace(target)
    return target, count


def render_cards(
    lecture_dir: Path,
    title: str,
    out_dir: Path,
    dpi, keep_temp, edition, bg, zf, sub, only,
) -> int:
    lec_dir = lecture_dir.resolve()
    src_dir = lec_dir / "source"
    content_tex = src_dir / "content.tex"
    student_tex = src_dir / f"{edition}.tex"
    if not content_tex.exists():
        raise FileNotFoundError(f"Missing {content_tex}")

    if __package__:
        from .text_checks import check_pdf, check_sources, config
    else:
        from text_checks import check_pdf, check_sources, config
    check_sources(lec_dir)
    if __package__:
        from .figure_audit import plan
        from .gallery import generate
    else:
        from figure_audit import plan
        from gallery import generate
    generate(lec_dir, plan(lec_dir), {s.strip() for s in only.split(",")} if only else None)
    content_macros, all_problems = load_problems(src_dir)
    problems = select_problems(all_problems, only)
    if not problems:
        raise RuntimeError(f"No problems detected in {content_tex}")

    student_preamble = extract_student_preamble(student_tex)
    theme = re.search(r"theme\s*=\s*(print|color)", student_tex.read_text("utf8")) if student_tex.exists() else None
    cards_tex_str = build_cards_tex(problems, student_preamble, content_macros, edition)

    if theme:
        cards_tex_str = cards_tex_str.replace("mode=lecture]", f"mode=lecture,theme={theme[1]}]", 1)
    cards_tex_path = src_dir / f"cards_{edition}.tex"
    cards_tex_path.write_text(cards_tex_str, encoding="utf-8")

    env = os.environ.copy()
    env["TEXINPUTS"] = os.pathsep.join((
        str(WORKSPACE_ROOT / "tex_core/classes"), str(WORKSPACE_ROOT / "tex_core/styles"),
        env.get("TEXINPUTS", ""), ""))

    cmd = ["lualatex", "-interaction=nonstopmode", "-halt-on-error", f"cards_{edition}.tex"]
    res = subprocess.run(cmd, cwd=src_dir, env=env, capture_output=True, text=True, encoding="utf8", errors="replace")
    cards_pdf = src_dir / f"cards_{edition}.pdf"
    if res.returncode != 0 or not cards_pdf.exists():
        tail = "\n".join((res.stdout + "\n" + res.stderr).splitlines()[-35:])
        raise RuntimeError(f"LuaLaTeX failed compiling cards_{edition}.tex:\n{tail}")

    out_dir.mkdir(parents=True, exist_ok=True)


    headings = re.findall(r"\\(?:questiongroup|lecturesection)\*?\s*\{([^{}]+)\}",
                          expanded_source(src_dir))
    check_pdf(cards_pdf, config(lec_dir), headings)
    with tempfile.TemporaryDirectory(prefix="math_cards_") as tmp:
        tmp_path = Path(tmp)
        raw_prefix = tmp_path / "raw"
        subprocess.run(
            ["pdftoppm", "-png", "-r", str(dpi), str(cards_pdf), str(raw_prefix)],
            check=True,
            capture_output=True,
        )
        raw_pngs = sorted(tmp_path.glob("raw-*.png"), key=lambda p: int(p.stem.split("-")[-1]))
        ends = [int(n) for n in (src_dir / f"cards_{edition}.pages").read_text().splitlines()]
        if len(ends) != len(problems) or ends[-1] != len(raw_pngs):
            raise RuntimeError("Card page mapping mismatch")
        pages = [tmp_path / f"crop{i}.png" for i in range(len(raw_pngs))]
        crop_cards_uniform_width(raw_pngs, pages, dpi=dpi)
        start = 0
        for idx, ((label, _), end) in enumerate(zip(problems, ends), 1):
            if end <= start:
                raise RuntimeError(f"Empty card: {label}")
            pieces = []
            for page in pages[start:end]:
                with Image.open(page) as im:
                    pieces.append(im.convert("RGB"))
            card = Image.new("RGB", (max(im.width for im in pieces), sum(im.height for im in pieces)), "white")
            y = 0
            for im in pieces:
                card.paste(im, (0, y))
                y += im.height
            if bg == "transparent":
                import numpy as np
                rgb = np.asarray(card, dtype=np.float32)
                alpha = 255 - rgb.min(axis=2, keepdims=True)
                rgb = 255 - (255 - rgb) * 255 / np.maximum(alpha, 1)
                card = Image.fromarray(np.concatenate((rgb, alpha), axis=2).clip(0, 255).astype("uint8"))
            original = all_problems.index(problems[idx-1])+1 if only else idx
            png = tmp_path / f"{original:02d}_{label}.png"
            card.save(png, dpi=(dpi, dpi))
            zf.write(png, Path(f"{title}_一题一图") / sub / png.name)
            start = end

    if not keep_temp:
        for ext in (".tex", ".pdf", ".aux", ".log", ".out", ".pages", ".mgsize"):
            f = src_dir / f"cards_{edition}{ext}"
            if f.exists():
                f.unlink()

    return len(problems)


def main():
    parser = argparse.ArgumentParser(description="Export 300 DPI student-edition per-problem PNG cards and ZIP.")
    parser.add_argument("--lecture-dir", required=True, help="Path to lecture directory containing source/content.tex")
    parser.add_argument("--title", required=True, help="Output ZIP title prefix, e.g. 第27讲_专题名称")
    parser.add_argument("--out-dir", default="release_out", help="Output directory for <title>_一题一图.zip")
    parser.add_argument("--dpi", type=int, default=300, help="Render DPI (default: 300)")
    parser.add_argument("--keep-temp", action="store_true", help="Keep source/cards_student.* temporary files")
    parser.add_argument("--cards-edition", choices=["student", "both"], default="student")
    parser.add_argument("--cards-bg", choices=["white", "transparent"], default="white")
    parser.add_argument("--only", help="Comma-separated exact labels, e.g. B3,B4")
    args = parser.parse_args()

    zip_path, count = export_problem_cards(
        lecture_dir=Path(args.lecture_dir),
        title=args.title,
        out_dir=Path(args.out_dir),
        dpi=args.dpi,
        cards_edition=args.cards_edition, cards_bg=args.cards_bg,
        keep_temp=args.keep_temp, only=args.only,
    )
    print(f"Exported {count} problem cards ({args.dpi} DPI) -> {zip_path} ({zip_path.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
