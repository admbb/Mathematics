#!/usr/bin/env python3
"""
环境一键自检脚本（Math Agent Workspace V2.0）
检查项：
  1. 终端命令：lualatex / pdftoppm / pdffonts / fc-list
  2. Python 依赖：Pillow (PIL) / numpy / pypdf（可选）
  3. CJK 字体：Noto Serif CJK SC / Noto Sans CJK SC / Noto Sans Mono CJK SC / Latin Modern Math
  4. 工作区核心资产：tex_core/classes/mathexam.cls 与 styles/*.sty、engine/*.py

用法：
  python3 scripts/verify_env.py
"""
import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent


def check_cmd(name: str):
    path = shutil.which(name)
    if not path:
        return False, "未找到命令"
    flag = "-v" if name in {"pdftoppm", "pdffonts"} else "--version"
    try:
        res = subprocess.run([name, flag], capture_output=True, text=True, timeout=5)
        lines = [ln.strip() for ln in (res.stdout + "\n" + res.stderr).splitlines() if ln.strip()]
        first = lines[0] if lines else path
        return True, first[:80]
    except Exception:
        return True, path


def check_py_pkg(module_name: str):
    spec = importlib.util.find_spec(module_name)
    return spec is not None


def check_fonts():
    required = [
        "Noto Serif CJK SC",
        "Noto Sans CJK SC",
        "Noto Sans Mono CJK SC",
        "Latin Modern Math",
    ]
    if not shutil.which("fc-list"):
        return {f: None for f in required}
    try:
        res = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True, timeout=10)
        families = res.stdout
    except Exception:
        return {f: None for f in required}
    out = {}
    for font in required:
        out[font] = font.lower() in families.lower()
    return out


def main():
    print("=" * 64)
    print("  Math Agent Workspace V2.0 — 环境健康自检")
    print("=" * 64)
    all_ok = True

    print("\n[1/4] 系统命令检查")
    for cmd, required in [("lualatex", True), ("pdftoppm", True), ("pdffonts", True), ("fc-list", False)]:
        ok, info = check_cmd(cmd)
        tag = "PASS" if ok else ("FAIL" if required else "WARN")
        if required and not ok:
            all_ok = False
        print(f"  [{tag}] {cmd:<10s} : {info}")

    print("\n[2/4] Python 依赖检查 (Python %d.%d.%d)" % sys.version_info[:3])
    for mod, label, required in [
        ("PIL", "Pillow (图像裁切与视觉预览)", True),
        ("numpy", "numpy (几何坐标计算)", True),
        ("pypdf", "pypdf (PDF 文本/页数读取，可选)", False),
    ]:
        ok = check_py_pkg(mod)
        tag = "PASS" if ok else ("FAIL" if required else "WARN")
        if required and not ok:
            all_ok = False
        print(f"  [{tag}] {mod:<10s} : {label}")

    print("\n[3/4] 排版字体检查")
    fonts = check_fonts()
    for fname, ok in fonts.items():
        if ok is None:
            print(f"  [WARN] {fname:<24s} : 无法通过 fc-list 检测")
        elif ok:
            print(f"  [PASS] {fname:<24s} : 已安装")
        else:
            all_ok = False
            print(f"  [FAIL] {fname:<24s} : 未找到，请安装对应字体")

    print("\n[4/4] 工作区核心文件检查")
    core_files = [
        "tex_core/classes/mathexam.cls",
        "tex_core/styles/mathfonts.sty",
        "tex_core/styles/mathgeometry.sty",
        "tex_core/styles/mgpalette.tex",
        "tex_core/styles/mathlayout.sty",
        "tex_core/styles/mathquestions.sty",
        "engine/mathgeo_pipeline.py",
        "engine/audit_build.py",
        "engine/export_problem_cards.py",
        "engine/package_release.py",
        "engine/palette.json",
    ]
    for rel in core_files:
        p = WORKSPACE_ROOT / rel
        ok = p.exists()
        if not ok:
            all_ok = False
        print(f"  [{'PASS' if ok else 'FAIL'}] {rel}")

    print("\n" + "=" * 64)
    if all_ok:
        print("  结果：ALL CHECKS PASSED（环境就绪，可直接执行讲义重构流水线）")
        print("=" * 64)
        sys.exit(0)
    else:
        print("  结果：存在 FAIL 项，请先补齐缺失依赖后再编译。")
        print("=" * 64)
        sys.exit(1)


if __name__ == "__main__":
    main()
