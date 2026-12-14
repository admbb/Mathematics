#!/usr/bin/env python3
"""MathVideo Agent Workspace 环境一键体检脚本。"""
import shutil
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))


def check_item(label: str, ok: bool, detail: str) -> bool:
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {label}: {detail}")
    return ok


def main() -> None:
    all_ok = True
    all_ok &= check_item("Python", sys.version_info >= (3, 10), sys.version.split()[0])

    for bin_name in ("ffmpeg", "ffprobe"):
        path = shutil.which(bin_name)
        all_ok &= check_item(bin_name, path is not None, path or "未安装，请先安装 FFmpeg")

    for mod_name in ("playwright", "fontTools", "PIL"):
        try:
            __import__(mod_name)
            check_item(f"Python包 {mod_name}", True, "已安装")
        except ImportError as exc:
            all_ok &= check_item(f"Python包 {mod_name}", False, f"缺失 ({exc})，请运行 pip install -r requirements.txt")

    katex_ok = (BASE_DIR / "assets" / "katex" / "katex.min.js").exists() and (
        BASE_DIR / "assets" / "katex" / "katex.min.css"
    ).exists()
    all_ok &= check_item("本地 KaTeX 资产", katex_ok, str(BASE_DIR / "assets" / "katex"))

    try:
        from engine.typography import ensure_standalone_sc_fonts
        meta = ensure_standalone_sc_fonts(BASE_DIR / "fonts")
        all_ok &= check_item(
            "独立 SC 简体字体",
            True,
            f"regular={meta['regular']['font_name']} | bold={meta['bold']['font_name']}",
        )
    except Exception as exc:
        all_ok &= check_item("独立 SC 简体字体", False, str(exc))

    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            exe = shutil.which("chromium") or shutil.which("google-chrome")
            browser = p.chromium.launch(headless=True, executable_path=exe) if exe else p.chromium.launch(headless=True)
            browser.close()
        all_ok &= check_item("Playwright Chromium", True, exe or "Playwright 内置 Chromium 可正常启动")
    except Exception as exc:
        all_ok &= check_item("Playwright Chromium", False, str(exc))

    print("\n" + ("全部环境体检通过，可以开始制作！" if all_ok else "存在未通过项，请按上方提示修复后再渲染。"))
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
