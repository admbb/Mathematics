import json
import re
import subprocess
import zipfile
from pathlib import Path
from PIL import Image
from engine.typography import HIGH_RISK_SC_CHARS

SKIP_CHAR_KEYS = {
    "path", "output_video", "final_frame", "srt_path", "id", "lesson_id",
    "method_id", "project", "style_version", "palette_mode", "language",
    "background", "multi_method_mode", "hero_type", "template",
}

EXCLUDE_DIR_NAMES = {"__pycache__", "_tmp_html", "fonts", ".git", ".venv", "venv"}
EXCLUDE_SUFFIXES = {".pyc", ".pyo", ".zip"}


def collect_all_chars(lesson_or_series: dict) -> set[str]:
    texts: list[str] = []

    def walk(obj):
        if isinstance(obj, str):
            texts.append(obj)
        elif isinstance(obj, list):
            for x in obj:
                walk(x)
        elif isinstance(obj, dict):
            for k, v in obj.items():
                if k not in SKIP_CHAR_KEYS:
                    walk(v)

    walk(lesson_or_series)
    chars = set(HIGH_RISK_SC_CHARS) | set("0123456789")
    for t in texts:
        cleaned = re.sub(r"\\[a-zA-Z]+", "", t)
        for ch in cleaned:
            if not ch.isspace() and ch not in ("$", "{", "}", "_", "^", "\\"):
                chars.add(ch)
    return chars


def verify_video_ffprobe(
    video_path: str | Path,
    expected_w: int = 1920,
    expected_h: int = 1080,
    expected_fps: int = 30,
) -> dict:
    p = Path(video_path)
    if not p.exists():
        return {"path": str(p), "status": "FAIL", "error": "File does not exist"}
    cmd = [
        "ffprobe", "-v", "error", "-show_entries",
        "stream=width,height,codec_name,pix_fmt,r_frame_rate,nb_frames,duration",
        "-show_entries", "format=size,duration",
        "-of", "json", str(p),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    info = json.loads(res.stdout)
    stream = info["streams"][0]
    fmt = info["format"]
    fps_num, fps_den = map(int, stream["r_frame_rate"].split("/"))
    actual_fps = fps_num / fps_den
    ok = (
        stream["width"] == expected_w
        and stream["height"] == expected_h
        and stream["codec_name"] == "h264"
        and stream["pix_fmt"] == "yuv420p"
        and abs(actual_fps - expected_fps) < 0.01
    )
    return {
        "path": str(p),
        "width": stream["width"],
        "height": stream["height"],
        "codec": stream["codec_name"],
        "pix_fmt": stream["pix_fmt"],
        "fps": actual_fps,
        "nb_frames": int(stream.get("nb_frames", 0)),
        "duration": float(fmt.get("duration", 0.0)),
        "size_bytes": int(fmt.get("size", 0)),
        "status": "PASS" if ok else "FAIL",
    }


def verify_image_dimensions(img_path: str | Path, expected_w: int, expected_h: int) -> dict:
    p = Path(img_path)
    if not p.exists():
        return {"path": str(p), "status": "FAIL", "error": "File does not exist"}
    with Image.open(p) as im:
        w, h = im.size
    return {
        "path": str(p),
        "width": w,
        "height": h,
        "status": "PASS" if (w == expected_w and h == expected_h) else "FAIL",
    }


def create_clean_deliverable_zip(project_dir: Path, zip_path: Path) -> dict:
    project_dir = project_dir.resolve()
    zip_path = zip_path.resolve()
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    included_files = 0
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in sorted(project_dir.rglob("*")):
            if not file_path.is_file():
                continue
            rel = file_path.relative_to(project_dir)
            if any(part in EXCLUDE_DIR_NAMES for part in rel.parts):
                continue
            if file_path.suffix.lower() in EXCLUDE_SUFFIXES:
                continue
            if file_path.name.startswith("_tmp_"):
                continue
            zf.write(file_path, arcname=f"{project_dir.name}/{rel.as_posix()}")
            included_files += 1
    return {
        "zip_path": str(zip_path),
        "included_files": included_files,
        "size_bytes": zip_path.stat().st_size,
        "status": "PASS" if included_files > 0 else "FAIL",
    }
