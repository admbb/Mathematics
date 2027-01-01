#!/usr/bin/env python3
"""
一键发布打包脚本（Math Agent Workspace V2.0 — 默认四件套交付）：
默认自动输出以下 4 份成品：
  1. <title>_教师解析版.pdf
  2. <title>_学生讲义版.pdf
  3. <title>_完整工程.zip（含 tex_core/、engine/、figures/ 全部 .ggb 与 TikZ、source/、pdf/、audit/）
  4. <title>_一题一图.zip（300 DPI 白底无答案学生版单题 PNG 卡片集，等宽留白）

用法示例：
  python3 engine/package_release.py \\
    --lecture-dir work/lecture27 \\
    --lecture-name lecture27 \\
    --title "第27讲_专题名称" \\
    --out-dir release_out
"""
import argparse
import json
import shutil
import sys
import zipfile
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
if str(WORKSPACE_ROOT / "engine") not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT / "engine"))

from export_problem_cards import export_problem_cards

SKIP_EXTS = {".aux", ".out", ".toc", ".pages", ".mgsize", ".fls", ".fdb_latexmk", ".synctex.gz"}
SKIP_DIRS = {"previews", "__pycache__"}


def main():
    parser = argparse.ArgumentParser(
        description="Package final 4-file deliverables: Teacher PDF, Student PDF, Project ZIP, and 300 DPI Problem Cards ZIP."
    )
    parser.add_argument("--lecture-dir", required=True, help="Path to compiled lecture directory")
    parser.add_argument("--lecture-name", required=True, help="Jobname prefix used in audit_build.py")
    parser.add_argument("--title", required=True, help="Output file title prefix, e.g. 第27讲_专题名称")
    parser.add_argument("--out-dir", default="release_out", help="Output directory for deliverables")
    parser.add_argument("--dpi", type=int, default=300, help="DPI for 一题一图 PNG cards (default: 300)")
    parser.add_argument("--skip-cards", action="store_true", help="Skip exporting <title>_一题一图.zip")
    parser.add_argument("--cards-edition", choices=["student", "both"], default="student")
    parser.add_argument("--cards-bg", choices=["white", "transparent"], default="white")
    args = parser.parse_args()

    lec_dir = Path(args.lecture_dir).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    from audit_build import fingerprint
    report_path = lec_dir / "audit" / "report.json"
    if not report_path.exists():
        raise SystemExit("Run audit_build.py before release")
    report = json.loads(report_path.read_text("utf8"))
    if (not all(report[ed]["ok"] for ed in ("student", "teacher"))
            or report.get("fingerprint") != fingerprint(lec_dir, args.lecture_name)):
        raise SystemExit("Audit failed or out of date. Re-run audit_build.py")
    from text_checks import config
    originals = {(lec_dir / item["original"]).resolve()
                 for item in config(lec_dir).get("comparisons", [])}
    approved_sheets = {k+".png" for k in report["review"].get("comparisons", {})}
    from visual_diff_sheet import pending
    if pending(lec_dir, report["review"].get("comparisons", {})):
        raise SystemExit("Review pending comparison sheets before release")
    st_pdf = lec_dir / "pdf" / f"{args.lecture_name}_student.pdf"
    te_pdf = lec_dir / "pdf" / f"{args.lecture_name}_teacher.pdf"
    assert st_pdf.exists(), f"Missing {st_pdf}"
    assert te_pdf.exists(), f"Missing {te_pdf}"

    out_te = out_dir / f"{args.title}_教师解析版.pdf"
    out_st = out_dir / f"{args.title}_学生讲义版.pdf"
    shutil.copy2(te_pdf, out_te)
    shutil.copy2(st_pdf, out_st)

    zip_path = out_dir / f"{args.title}_完整工程.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        # 1. Include tex_core/ and engine/
        for folder in ("tex_core", "engine"):
            base = WORKSPACE_ROOT / folder
            for p in sorted(base.rglob("*")):
                if p.is_file() and not any(part in SKIP_DIRS for part in p.parts):
                    zf.write(p, Path("math-project") / p.relative_to(WORKSPACE_ROOT))
        # 2. Include lecture_dir cleanly
        for p in sorted(lec_dir.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(lec_dir)
            if rel.parts[:2] == ("audit", "comparisons") and p.name not in approved_sheets:
                continue
            if rel.parts[0] == "originals" or p.resolve() in originals:
                continue
            if "previews" in rel.parts and p.name.startswith("preview_grid") and p.suffix == ".png":
                zf.write(p, Path("math-project") / args.lecture_name / rel)
                continue
            if any(part in SKIP_DIRS for part in rel.parts) or p.suffix in SKIP_EXTS:
                continue
            if rel.parts[:1] == ("source",) and (
                p.suffix in {".pdf", ".log"} or p.name.startswith(("cards_student", "cards_teacher"))
            ):
                continue
            zf.write(p, Path("math-project") / args.lecture_name / rel)

    cards_zip = None
    card_count = 0
    if not args.skip_cards:
        cards_zip, card_count = export_problem_cards(
            lecture_dir=lec_dir,
            title=args.title,
            out_dir=out_dir,
            dpi=args.dpi,
            cards_edition=args.cards_edition, cards_bg=args.cards_bg,
        )

    print("Release created (4-file turnkey bundle):")
    print(" -", out_te, f"({out_te.stat().st_size / 1024:.1f} KB)")
    print(" -", out_st, f"({out_st.stat().st_size / 1024:.1f} KB)")
    print(" -", zip_path, f"({zip_path.stat().st_size / 1024:.1f} KB)")
    if cards_zip is not None:
        print(" -", cards_zip, f"({card_count} cards @ {args.dpi} DPI, {cards_zip.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
