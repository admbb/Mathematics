import os
import platform
import shutil
from pathlib import Path
from fontTools.ttLib import TTCollection, TTFont

REQUIRED_MATH_SYMBOLS = list("⊥∠△∥⇔⇒∵∴≠≤≥≈±×÷−αβθπΔ∑∏∫∞√∂")
HIGH_RISK_SC_CHARS = list("与骨直真复海每敏道通远边过退次令角关平半画图线圆证数学垂积导趋")


def find_sc_ttc_index(ttc_path: str) -> tuple[int, str]:
    ttc = TTCollection(ttc_path)
    for idx, font in enumerate(ttc.fonts):
        names = [
            rec.toUnicode()
            for rec in font["name"].names
            if rec.nameID in (1, 4, 6)
        ]
        joined = " ".join(names).upper()
        if ("SC" in joined or "SIMPLIFIED" in joined) and not any(
            bad in joined for bad in ("JP", "KR", "TC", "HK", "JAPANESE", "KOREAN")
        ):
            return idx, " | ".join(dict.fromkeys(names))
    raise RuntimeError(f"未在 {ttc_path} 中找到规范简体中文(SC)子字体")


def _candidate_font_paths() -> dict[str, list[str]]:
    system = platform.system()
    if system == "Linux":
        return {
            "regular": [
                "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
                "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
                "/usr/share/fonts/opentype/noto/NotoSansCJKsc-Regular.otf",
                "/usr/share/fonts/truetype/noto/NotoSansSC-Regular.ttf",
            ],
            "bold": [
                "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
                "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
                "/usr/share/fonts/opentype/noto/NotoSansCJKsc-Bold.otf",
                "/usr/share/fonts/truetype/noto/NotoSansSC-Bold.ttf",
            ],
        }
    elif system == "Windows":
        win_fonts = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
        return {
            "regular": [
                os.path.join(win_fonts, "SourceHanSansSC-Regular.otf"),
                os.path.join(win_fonts, "NotoSansCJKsc-Regular.otf"),
                os.path.join(win_fonts, "msyh.ttc"),
            ],
            "bold": [
                os.path.join(win_fonts, "SourceHanSansSC-Bold.otf"),
                os.path.join(win_fonts, "NotoSansCJKsc-Bold.otf"),
                os.path.join(win_fonts, "msyhbd.ttc"),
            ],
        }
    else:
        return {
            "regular": [
                "/Library/Fonts/SourceHanSansSC-Regular.otf",
                "/Library/Fonts/NotoSansCJKsc-Regular.otf",
                "/System/Library/Fonts/PingFang.ttc",
            ],
            "bold": [
                "/Library/Fonts/SourceHanSansSC-Bold.otf",
                "/Library/Fonts/NotoSansCJKsc-Bold.otf",
                "/System/Library/Fonts/PingFang.ttc",
            ],
        }


def ensure_standalone_sc_fonts(fonts_dir: str | Path) -> dict[str, dict]:
    fonts_dir = Path(fonts_dir)
    fonts_dir.mkdir(parents=True, exist_ok=True)
    targets = {
        "regular": fonts_dir / "NotoSansCJKsc-Regular.otf",
        "bold": fonts_dir / "NotoSansCJKsc-Bold.otf",
    }
    candidates = _candidate_font_paths()
    metadata: dict[str, dict] = {}

    for weight_key, out_path in targets.items():
        if not out_path.exists():
            src = next((p for p in candidates[weight_key] if Path(p).exists()), None)
            if src is None:
                raise FileNotFoundError(
                    f"未找到规范简体中文(SC)字体源文件 ({weight_key})，请安装 fonts-noto-cjk 或手动放入 {out_path}"
                )
            if src.lower().endswith((".ttc", ".otc")):
                idx, font_name = find_sc_ttc_index(src)
                ttc = TTCollection(src)
                ttc.fonts[idx].save(str(out_path))
                metadata[weight_key] = {
                    "path": str(out_path),
                    "source": src,
                    "ttc_index": idx,
                    "font_name": font_name,
                }
            else:
                shutil.copy2(src, out_path)
                tt = TTFont(str(out_path))
                names = [
                    rec.toUnicode()
                    for rec in tt["name"].names
                    if rec.nameID in (1, 4, 6)
                ]
                metadata[weight_key] = {
                    "path": str(out_path),
                    "source": src,
                    "ttc_index": None,
                    "font_name": " | ".join(dict.fromkeys(names)),
                }
        else:
            tt = TTFont(str(out_path))
            names = [
                rec.toUnicode()
                for rec in tt["name"].names
                if rec.nameID in (1, 4, 6)
            ]
            joined = " ".join(names).upper()
            if any(bad in joined for bad in ("JP", "KR", "TC", "HK")):
                raise RuntimeError(f"字体 {out_path} 包含非 SC 地区标识: {names}")
            metadata[weight_key] = {
                "path": str(out_path),
                "source": "cached",
                "ttc_index": None,
                "font_name": " | ".join(dict.fromkeys(names)),
            }
    return metadata


def check_cmap_coverage(font_path: str | Path, text_chars: set[str]) -> dict:
    tt = TTFont(str(font_path))
    cmap = tt.getBestCmap() or {}
    missing = []
    for ch in sorted(text_chars):
        if ord(ch) < 32 or ch.isspace():
            continue
        if ord(ch) not in cmap:
            missing.append({"char": ch, "codepoint": f"U+{ord(ch):04X}"})
    return {
        "font_path": str(font_path),
        "checked_count": len(text_chars),
        "missing_count": len(missing),
        "missing": missing,
        "status": "PASS" if not missing else "FAIL",
    }
