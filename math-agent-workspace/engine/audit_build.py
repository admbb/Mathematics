#!/usr/bin/env python3
"""
通用双版（学生讲义版 / 教师解析版）LuaLaTeX 编译、自动化审计与 PNG 预览渲染脚本。
用法示例：
  python3 engine/audit_build.py --lecture-dir examples/lecture26_complete --name lecture26
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
CLASSES_DIR = WORKSPACE_ROOT / "tex_core" / "classes"
STYLES_DIR = WORKSPACE_ROOT / "tex_core" / "styles"


def fingerprint(root, name):
    digest = hashlib.sha256()
    paths = [root / "project.json", root / "verify_math.py", root / "build_figures.py", root / "student_guard.json", root / "figure_plan.json", root / "gallery_plan.json"]
    project = root / "project.json"
    if project.exists():
        for item in json.loads(project.read_text("utf8")).get("comparisons", []):
            original = (root / item["original"]).resolve()
            if not original.is_relative_to(root.resolve()):
                raise ValueError("Original outside project")
            paths.append(original)
    paths += [root / "pdf" / f"{name}_{ed}.pdf" for ed in ("student", "teacher")]
    for folder in (root / "source", root / "problems", root / "figures", WORKSPACE_ROOT / "tex_core"):
        paths.extend(sorted(p for p in folder.rglob("*") if p.is_file()
                            and p.suffix in {".tex", ".sty", ".cls", ".tikz", ".png", ".jpg", ".ggb", ".py"}
                            and not p.name.startswith(("cards_student.", "cards_teacher."))))
    # Review annotations may change after compilation. Protect IDs and page mappings.
    index = root / "problem_index.csv"
    if index.exists():
        import csv
        with index.open(encoding="utf-8-sig", newline="") as file:
            for row in csv.DictReader(file):
                digest.update(json.dumps([row.get(k) for k in sorted(row) if k != "labels"]).encode())
    for path in paths:
        if path.is_file():
            digest.update(path.name.encode())
            digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def preflight(root, required):
    issues = []
    for folder in ("source", "problems", "figures"):
        for path in (root / folder).rglob("*"):
            if path.suffix not in {".tex", ".tikz", ".sty"} or path.name.startswith("cards_"):
                continue
            for number, line in enumerate(path.read_text("utf8").splitlines(), 1):
                code = re.split(r"(?<!\\)%", line)[0]
                for token in re.findall(r"\\setminus\b|[➀-➉]", code):
                    fix = r"\backslash" if token.startswith("\\") else chr(ord(token)-ord("➀")+ord("①"))
                    issues.append(f"{path}:{number}: {token} -> {fix}")
    if issues:
        raise SystemExit("\n".join(issues))
    script = root / "verify_math.py"
    if required or script.exists():
        if not script.is_file():
            raise SystemExit(f"Missing {script}")
        result = subprocess.run([sys.executable, "-u", str(script)], cwd=root,
                                env={**os.environ, "PYTHONOPTIMIZE": "0", "PYTHONUTF8": "1"},
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        (root / "audit" / "verify_math.log").write_bytes(result.stdout)
        print(result.stdout.decode("utf8", "replace"))
        if result.returncode:
            raise SystemExit("Math verification failed")


def contact_sheets(pages, folder):
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("preview_grid*.png"):
        if re.fullmatch(r"preview_grid(?:_\d+)?\.png", old.name):
            old.unlink()
    for start in range(0, len(pages), 12):
        part = pages[start:start + 12]
        sheet = Image.new("RGB", (4*410, ((len(part)+3)//4)*580), "#dddddd")
        draw = ImageDraw.Draw(sheet)
        for i, path in enumerate(part):
            with Image.open(path) as page:
                page.thumbnail((400, 550))
                x, y = i % 4 * 410, i // 4 * 580
                sheet.paste(page, (x+5, y+5))
                draw.text((x+5, y+557), f"Page {start+i+1}", fill="black")
        suffix = f"_{start//12+1}" if start else ""
        sheet.save(folder / f"preview_grid{suffix}.png")


def run_lualatex(src_dir: Path, pdf_dir: Path, audit_dir: Path, prev_dir: Path, tex_name: str, jobname: str) -> dict:
    env = os.environ.copy()
    env["TEXINPUTS"] = os.pathsep.join((str(CLASSES_DIR), str(STYLES_DIR), env.get("TEXINPUTS", ""), ""))
    cmd = [
        "lualatex",
        "-interaction=nonstopmode",
        "-halt-on-error",
        f"-jobname={jobname}",
        tex_name,
    ]
    logs = []
    for p in (1, 2):
        res = subprocess.run(cmd, cwd=src_dir, env=env, capture_output=True, text=True, encoding="utf8", errors="replace")
        logs.append(f"=== {jobname} pass {p} (rc={res.returncode}) ===\n" + res.stdout + res.stderr)
        if res.returncode != 0:
            (audit_dir / f"{jobname}_fail.log").write_text("\n".join(logs), encoding="utf-8")
            tail = "\n".join((res.stdout + res.stderr).splitlines()[-45:])
            print(f"[ERROR] {jobname} pass {p} failed:\n{tail}")
            return {"ok": False, "rc": res.returncode, "log": "\n".join(logs)}

    pdf_src = src_dir / f"{jobname}.pdf"
    pdf_dst = pdf_dir / f"{jobname}.pdf"
    shutil.copy2(pdf_src, pdf_dst)

    pass2_log = (src_dir / f"{jobname}.log").read_text("utf8", errors="replace")
    warnings = re.findall(r"^.*(?:Warning:|Underfull ).*$", pass2_log, re.M)
    overfull_h = re.findall(r"Overfull \\hbox.*", pass2_log)
    overfull_v = re.findall(r"Overfull \\vbox.*", pass2_log)
    undef_ref = re.findall(r"LaTeX Warning: Reference .* undefined", pass2_log)
    missing_char = re.findall(r"Missing character:.*", pass2_log)
    unused_opt = re.findall(r"LaTeX Warning: Unused global option.*", pass2_log)

    fonts_res = subprocess.run(["pdffonts", str(pdf_dst)], capture_output=True, text=True, encoding="utf8", errors="replace")
    font_lines = [ln for ln in fonts_res.stdout.splitlines()[2:] if ln.strip()]
    all_embedded = bool(font_lines) and fonts_res.returncode == 0
    for ln in font_lines:
        parts = ln.split()
        if parts[-5] != "yes":
            all_embedded = False

    out_prefix = prev_dir / jobname
    for old in prev_dir.glob(f"{jobname}-*.png"):
        old.unlink()
    subprocess.run(["pdftoppm", "-png", "-r", "140", str(pdf_dst), str(out_prefix)], check=True)
    pngs = sorted(prev_dir.glob(f"{jobname}-*.png"))

    contact_sheets(pngs, prev_dir / jobname)
    max_chroma = 0.0
    for png in pngs:
        arr = np.asarray(Image.open(png).convert("RGB"), dtype=np.float32)
        chroma = float(np.max(np.max(arr, axis=2) - np.min(arr, axis=2)))
        if chroma > max_chroma:
            max_chroma = chroma

    ok = bool(pngs and all_embedded and not (warnings or overfull_h or overfull_v or missing_char))
    fail = audit_dir / f"{jobname}_fail.log"
    if ok:
        fail.unlink(missing_ok=True)
    else:
        fail.write_text(pass2_log, encoding="utf8")
    return {
        "ok": ok,
        "warnings": warnings,
        "rc": 0,
        "pdf": "pdf/" + pdf_dst.name,
        "pages": len(pngs),
        "overfull_hbox_count": len(overfull_h),
        "overfull_hbox_samples": overfull_h[:5],
        "overfull_vbox_count": len(overfull_v),
        "undefined_refs": len(undef_ref),
        "missing_chars": len(missing_char),
        "unused_options": len(unused_opt),
        "fonts_count": len(font_lines),
        "all_fonts_embedded": all_embedded,
        "max_rgb_chroma": round(max_chroma, 1),
        "log": "\n".join(logs),
    }


def main():
    parser = argparse.ArgumentParser(description="Compile & audit Student/Teacher math lecture PDFs.")
    parser.add_argument("--lecture-dir", required=True, help="Path to lecture directory containing source/")
    parser.add_argument("--name", default="lecture", help="Base jobname prefix (e.g. lecture26)")
    parser.add_argument("--verify", action="store_true", help="Require verify_math.py")
    args = parser.parse_args()

    lec_dir = Path(args.lecture_dir).resolve()
    src_dir = lec_dir / "source"
    pdf_dir = lec_dir / "pdf"
    audit_dir = lec_dir / "audit"
    prev_dir = lec_dir / "previews"
    for d in (pdf_dir, audit_dir, prev_dir):
        d.mkdir(parents=True, exist_ok=True)

    (audit_dir / "report.json").unlink(missing_ok=True)
    from text_checks import check_pdf, check_sources, config
    grade_warnings = check_sources(lec_dir)
    preflight(lec_dir, args.verify)
    from figure_audit import plan, verify_source, measurements
    specs = plan(lec_dir)
    geometry = {key: verify_source(lec_dir, key, spec) for key, spec in specs.items()}
    from gallery import generate
    from export_problem_cards import load_problems
    _, problems = load_problems(src_dir)
    generate(lec_dir, specs, problem_ids=[key for key, _ in problems])
    st = run_lualatex(src_dir, pdf_dir, audit_dir, prev_dir, "student.tex", f"{args.name}_student")
    te = run_lualatex(src_dir, pdf_dir, audit_dir, prev_dir, "teacher.tex", f"{args.name}_teacher")

    compile_log = st.get("log", "") + "\n\n" + te.get("log", "")
    (audit_dir / "compile.log").write_text(compile_log, encoding="utf-8")

    review = {}
    if st["ok"] and te["ok"]:
        from student_audit import audit
        review = audit(lec_dir, args.name, [key for key, _ in problems],
                       {"student": st["pages"], "teacher": te["pages"]})
        review["grade_warnings"] = grade_warnings
        review["words_to_review"] = {ed: check_pdf(pdf_dir / f"{args.name}_{ed}.pdf", config(lec_dir))
                                     for ed in ("student", "teacher")}
        from visual_diff_sheet import build
        review["comparisons"] = build(lec_dir, args.name)
        review["geometry"] = geometry
        review["sizes"] = measurements(lec_dir, args.name, specs)
        if review["errors"] or (args.verify and review["unresolved_pages"]):
            st["ok"] = False
    report = {
        "review": review,
        "fingerprint": fingerprint(lec_dir, args.name),
        "verified": (lec_dir / "verify_math.py").is_file(),
        "student": {k: v for k, v in st.items() if k != "log"},
        "teacher": {k: v for k, v in te.items() if k != "log"},
    }
    (audit_dir / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not (st.get("ok") and te.get("ok")):
        sys.exit(1)


if __name__ == "__main__":
    main()
