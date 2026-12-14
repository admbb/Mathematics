import argparse
import json
import os
import re
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

from engine.encoder import VideoPipeEncoder, concat_videos, write_srt
from engine.typography import check_cmap_coverage, ensure_standalone_sc_fonts
from engine.validator import (
    collect_all_chars,
    create_clean_deliverable_zip,
    verify_image_dimensions,
    verify_video_ffprobe,
)
from templates.chapter_card import build_comparison_page_html, build_transition_card_html
from templates.cover_base import build_cover_html, build_font_probe_html, default_cover_hero_svg
from templates.lesson_canvas_starter import build_lesson_canvas_html

# === 新题接入点：替换为本题自定义画布函数与封面主图 SVG 函数 ===
TOPIC_CANVAS_BUILDER = build_lesson_canvas_html
TOPIC_COVER_HERO_FN = default_cover_hero_svg

os.environ["LANG"] = "zh_CN.UTF-8"
os.environ["LC_ALL"] = "zh_CN.UTF-8"

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
TMP_HTML_DIR = OUTPUT_DIR / "_tmp_html"


def _verify_page(page, html_path: Path, width: int, height: int, init_js: str | None = None) -> dict:
    page.set_viewport_size({"width": width, "height": height})
    page.goto(html_path.resolve().as_uri(), wait_until="load")
    if init_js:
        page.evaluate(init_js)
    diag = page.evaluate("verifyRuntimeFontsAndDom()")
    if diag["hasRawLatex"] or diag["hasUnicodeSub"] or diag.get("hasCircledNum"):
        raise RuntimeError(f"DOM leak on {html_path.name}: {diag}")
    if not diag["loadedSC"]:
        raise RuntimeError(f"TextbookSansSC not loaded on {html_path.name}: {diag}")
    return diag


def _load_val(val_path: Path, series: dict, font_meta: dict, cmap_reg: dict, cmap_bold: dict) -> dict:
    if val_path.exists():
        data = json.loads(val_path.read_text(encoding="utf-8"))
        data["cmap_checks"] = {"regular": cmap_reg, "bold": cmap_bold}
        return data
    return {
        "style_version": series.get("style_version", "1.5"),
        "palette_mode": series.get("palette_mode", "mode_a"),
        "font_metadata": font_meta,
        "cmap_checks": {"regular": cmap_reg, "bold": cmap_bold},
        "lessons": {},
    }


def chapter_duration(chapter: dict) -> float:
    return max(sc["start"] + sc["duration"] for sc in chapter["scenes"])


def _resolve_method_indices(step: str, total_methods: int) -> list[int]:
    if step == "all":
        return list(range(total_methods))
    m = re.fullmatch(r"m(\d+)", step)
    if m:
        idx = int(m.group(1)) - 1
        if 0 <= idx < total_methods:
            return [idx]
        raise ValueError(f"Requested {step}, but only {total_methods} method(s) defined in series.json")
    return []


def main() -> None:
    parser = argparse.ArgumentParser(
        description="MathVideo V 1.5 模块化分步渲染主控程序"
    )
    parser.add_argument(
        "--step",
        default="preview",
        help="执行步骤：preview | covers | intro | m1..mN | concat | pack | all",
    )
    parser.add_argument(
        "--series",
        default=None,
        help="自定义 series JSON 路径（默认 lessons/series.json，若不存在则回退至 lessons/series.template.json）",
    )
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    TMP_HTML_DIR.mkdir(parents=True, exist_ok=True)

    if args.series:
        series_path = Path(args.series)
    else:
        series_path = BASE_DIR / "lessons" / "series.json"
        if not series_path.exists():
            series_path = BASE_DIR / "lessons" / "series.template.json"

    series = json.loads(series_path.read_text(encoding="utf-8"))
    palette_mode = series.get("palette_mode", "mode_a")
    fps = series.get("fps", 30)
    lesson = series["lessons"][0]
    lesson.get("covers", {}).pop("footer_line", None)
    for chapter in [lesson.get("intro"), *lesson["methods"]]:
        if chapter is None:
            continue
        end = 0.0
        for sc in chapter["scenes"]:
            if sc["start"] < end - 1e-8 or sc["duration"] <= 0:
                raise ValueError("分镜须按时间排列，时长为正且不能重叠")
            end = sc["start"] + sc["duration"]
        if not end:
            raise ValueError("章节缺少分镜")
    lid = lesson["lesson_id"]
    l_out = OUTPUT_DIR / lid
    l_out.mkdir(parents=True, exist_ok=True)

    if args.step == "pack":
        zip_path = OUTPUT_DIR / f"{lid}_deliverable.zip"
        res = create_clean_deliverable_zip(BASE_DIR, zip_path)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return

    font_meta = ensure_standalone_sc_fonts(BASE_DIR / "fonts")
    all_chars = collect_all_chars(series)
    cmap_reg = check_cmap_coverage(font_meta["regular"]["path"], all_chars)
    cmap_bold = check_cmap_coverage(font_meta["bold"]["path"], all_chars)
    if cmap_reg["status"] != "PASS" or cmap_bold["status"] != "PASS":
        raise RuntimeError(f"Missing chars in SC font: {cmap_reg}, {cmap_bold}")

    (l_out / "storyboard.json").write_text(json.dumps(lesson, ensure_ascii=False, indent=2), encoding="utf-8")

    val_path = OUTPUT_DIR / "validation.json"
    validation = _load_val(val_path, series, font_meta, cmap_reg, cmap_bold)
    l_val = validation["lessons"].setdefault(lid, {"covers": {}, "videos": {}, "runtime_dom": {}})

    lhtml = TMP_HTML_DIR / f"{lid}.html"
    lhtml.write_text(TOPIC_CANVAS_BUILDER(BASE_DIR, lesson, palette_mode=palette_mode), encoding="utf-8")

    methods = lesson.get("methods", [])
    method_indices = _resolve_method_indices(args.step, len(methods))

    with sync_playwright() as p:
        exe = shutil.which("chromium") or shutil.which("google-chrome")
        browser = p.chromium.launch(headless=True, executable_path=exe) if exe else p.chromium.launch(headless=True)
        page = browser.new_context(locale="zh-CN", device_scale_factor=1).new_page()

        if args.step == "preview":
            previews: list[tuple[str, str]] = []
            for idx, chapter in enumerate([lesson.get("intro"), *methods], start=-1):
                if not chapter:
                    continue
                tag = "intro" if idx == -1 else f"m{idx+1}"
                for number, sc in enumerate(chapter["scenes"], 1):
                    at = sc["start"] + 0.5 * sc["duration"]
                    previews.append((f"prev_{tag}_step{number:02d}.png", f"renderFrame({idx}, {at})"))
                end_t = max(0, chapter_duration(chapter) - 1 / fps)
                previews.append((f"prev_{tag}_final.png", f"renderFrame({idx}, {end_t})"))

            for fname, js_call in previews:
                _verify_page(page, lhtml, 1920, 1080, js_call)
                page.screenshot(path=str(TMP_HTML_DIR / fname), type="png")

            chtml = TMP_HTML_DIR / f"{lid}_cover_16x9.html"
            chtml.write_text(
                build_cover_html(BASE_DIR, lesson, "16:9", hero_svg_fn=TOPIC_COVER_HERO_FN, palette_mode=palette_mode),
                encoding="utf-8",
            )
            _verify_page(page, chtml, 1920, 1080)
            page.screenshot(path=str(TMP_HTML_DIR / "prev_cover_16x9.png"), type="png")

            if lesson.get("overall_comparison"):
                cmp_html = TMP_HTML_DIR / f"{lid}_cmp.html"
                cmp_html.write_text(build_comparison_page_html(BASE_DIR, lesson, palette_mode=palette_mode), encoding="utf-8")
                _verify_page(page, cmp_html, 1920, 1080)
                page.screenshot(path=str(TMP_HTML_DIR / "prev_cmp.png"), type="png")

            browser.close()
            print(f"Preview screenshots exported to {TMP_HTML_DIR} ({len(previews) + 2} images). Please visually inspect before encoding.")
            return

        if args.step in ("all", "covers"):
            probe_html = TMP_HTML_DIR / "font_probe_sc.html"
            probe_html.write_text(build_font_probe_html(BASE_DIR, all_chars, palette_mode=palette_mode), encoding="utf-8")
            validation["font_probe_dom"] = _verify_page(page, probe_html, 1920, 1400)
            page.screenshot(path=str(OUTPUT_DIR / "font_probe_sc.png"), type="png")

            for ratio, (cw, ch), fname in [
                ("16:9", (1920, 1080), "cover_16x9.png"),
                ("4:3", (1600, 1200), "cover_4x3.png"),
                ("3:4", (1200, 1600), "cover_3x4.png"),
            ]:
                chtml = TMP_HTML_DIR / f"{lid}_cover_{ratio.replace(':', 'x')}.html"
                chtml.write_text(
                    build_cover_html(BASE_DIR, lesson, ratio, hero_svg_fn=TOPIC_COVER_HERO_FN, palette_mode=palette_mode),
                    encoding="utf-8",
                )
                l_val["runtime_dom"][f"cover_{ratio}"] = _verify_page(page, chtml, cw, ch)
                cpng = l_out / fname
                page.screenshot(path=str(cpng), type="png")
                l_val["covers"][ratio] = verify_image_dimensions(cpng, cw, ch)

        if args.step in ("all", "intro") and lesson.get("intro"):
            intro = lesson["intro"]
            _verify_page(page, lhtml, 1920, 1080, "renderFrame(-1, 0)")
            idur = chapter_duration(intro)
            nframes = round(idur * fps)
            intro_mp4 = l_out / "intro.mp4"
            enc = VideoPipeEncoder(intro_mp4, 1920, 1080, fps)
            last_png = b""
            for fi in range(nframes):
                page.evaluate(f"renderFrame(-1, {fi / fps:.6f})")
                png_b = page.screenshot(type="png")
                enc.write_png_bytes(png_b)
                last_png = png_b
            enc.close()
            (l_out / "intro_final_frame.png").write_bytes(last_png)
            l_val["runtime_dom"]["intro"] = page.evaluate("verifyRuntimeFontsAndDom()")
            i_srt = [(sc["start"], sc["start"] + sc["duration"], sc.get("srt_caption", sc["caption"])) for sc in intro["scenes"]]
            write_srt(i_srt, l_out / "intro.srt")
            l_val["videos"]["intro"] = verify_video_ffprobe(intro_mp4)

        for m_idx in method_indices:
            m = methods[m_idx]
            if len(methods) > 1 or lesson.get("intro"):
                thtml = TMP_HTML_DIR / f"{lid}_trans_{m_idx+1}.html"
                thtml.write_text(build_transition_card_html(BASE_DIR, m, palette_mode=palette_mode), encoding="utf-8")
                _verify_page(page, thtml, 1920, 1080, "renderTransitionFrame(1.0)")
                tmp_t = l_out / f"_tmp_trans_{m_idx+1}.mp4"
                enc_t = VideoPipeEncoder(tmp_t, 1920, 1080, fps)
                for fi in range(round(2.5 * fps)):
                    page.evaluate(f"renderTransitionFrame({fi / fps:.6f})")
                    enc_t.write_png_bytes(page.screenshot(type="png"))
                enc_t.close()

            _verify_page(page, lhtml, 1920, 1080, f"renderFrame({m_idx}, 0)")
            mdur = chapter_duration(m)
            nframes = round(mdur * fps)
            m_mp4 = l_out / f"{m['method_id']}.mp4"
            enc = VideoPipeEncoder(m_mp4, 1920, 1080, fps)
            last_png = b""
            for fi in range(nframes):
                page.evaluate(f"renderFrame({m_idx}, {fi / fps:.6f})")
                png_b = page.screenshot(type="png")
                enc.write_png_bytes(png_b)
                last_png = png_b
            enc.close()

            (l_out / f"{m['method_id']}_final_frame.png").write_bytes(last_png)
            l_val["runtime_dom"][m["method_id"]] = page.evaluate("verifyRuntimeFontsAndDom()")
            m_srt = [(sc["start"], sc["start"] + sc["duration"], sc.get("srt_caption", sc["caption"])) for sc in m["scenes"]]
            write_srt(m_srt, l_out / f"{m['method_id']}.srt")
            l_val["videos"][m["method_id"]] = verify_video_ffprobe(m_mp4)

        if args.step in ("all", "concat"):
            segment_paths: list[Path] = []
            combined_srt: list[tuple[float, float, str]] = []
            time_cursor = 0.0

            if lesson.get("intro") and (l_out / "intro.mp4").exists():
                intro = lesson["intro"]
                segment_paths.append(l_out / "intro.mp4")
                for sc in intro["scenes"]:
                    combined_srt.append((time_cursor + sc["start"], time_cursor + sc["start"] + sc["duration"], sc.get("srt_caption", sc["caption"])))
                time_cursor += chapter_duration(intro)

            for m_idx, m in enumerate(methods):
                if len(methods) > 1 or lesson.get("intro"):
                    tmp_t = l_out / f"_tmp_trans_{m_idx+1}.mp4"
                    if not tmp_t.exists():
                        thtml = TMP_HTML_DIR / f"{lid}_trans_{m_idx+1}.html"
                        thtml.write_text(build_transition_card_html(BASE_DIR, m, palette_mode=palette_mode), encoding="utf-8")
                        _verify_page(page, thtml, 1920, 1080, "renderTransitionFrame(1.0)")
                        enc_t = VideoPipeEncoder(tmp_t, 1920, 1080, fps)
                        for fi in range(round(2.5 * fps)):
                            page.evaluate(f"renderTransitionFrame({fi / fps:.6f})")
                            enc_t.write_png_bytes(page.screenshot(type="png"))
                        enc_t.close()
                    segment_paths.append(tmp_t)
                    time_cursor += 2.5

                segment_paths.append(l_out / f"{m['method_id']}.mp4")
                for sc in m["scenes"]:
                    combined_srt.append((time_cursor + sc["start"], time_cursor + sc["start"] + sc["duration"], sc.get("srt_caption", sc["caption"])))
                time_cursor += chapter_duration(m)

            if lesson.get("overall_comparison"):
                cmp_html = TMP_HTML_DIR / f"{lid}_cmp.html"
                cmp_html.write_text(build_comparison_page_html(BASE_DIR, lesson, palette_mode=palette_mode), encoding="utf-8")
                l_val["runtime_dom"]["comparison"] = _verify_page(page, cmp_html, 1920, 1080)
                cmp_png = page.screenshot(type="png")
                (l_out / "final_frame.png").write_bytes(cmp_png)
                tmp_c = l_out / "_tmp_cmp.mp4"
                enc_c = VideoPipeEncoder(tmp_c, 1920, 1080, fps)
                enc_c.write_png_bytes(cmp_png, repeat=round(8.0 * fps))
                enc_c.close()
                segment_paths.append(tmp_c)
                combined_srt.append((time_cursor, time_cursor + 8.0, lesson.get("overall_summary", "")))

            lesson_mp4 = l_out / "lesson.mp4"
            concat_videos(segment_paths, lesson_mp4)
            write_srt(combined_srt, l_out / "captions.srt")
            l_val["videos"]["lesson"] = verify_video_ffprobe(lesson_mp4)

            for sp in segment_paths:
                if sp.name.startswith("_tmp_"):
                    sp.unlink(missing_ok=True)

        browser.close()

    val_path.write_text(json.dumps(validation, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Step '{args.step}' completed successfully.")


if __name__ == "__main__":
    main()
