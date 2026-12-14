import io
import re
import subprocess
from pathlib import Path
from PIL import Image


class VideoPipeEncoder:
    def __init__(self, output_path: str | Path, width: int = 1920, height: int = 1080, fps: int = 30):
        self.output_path = Path(output_path)
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            "ffmpeg", "-y",
            "-f", "rawvideo",
            "-pixel_format", "rgb24",
            "-video_size", f"{width}x{height}",
            "-framerate", str(fps),
            "-i", "pipe:0",
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "17",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            str(self.output_path),
        ]
        self.proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )

    def write_png_bytes(self, png_bytes: bytes, repeat: int = 1) -> None:
        with Image.open(io.BytesIO(png_bytes)) as im:
            rgb = im.convert("RGB").tobytes()
        for _ in range(repeat):
            self.proc.stdin.write(rgb)

    def close(self) -> None:
        if self.proc.stdin:
            self.proc.stdin.close()
        stderr = self.proc.stderr.read().decode("utf-8", errors="replace") if self.proc.stderr else ""
        ret = self.proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg encoding failed for {self.output_path}:\n{stderr}")


def concat_videos(segment_paths: list[Path], output_path: Path) -> None:
    list_file = output_path.parent / "_concat_list.txt"
    with open(list_file, "w", encoding="utf-8") as f:
        for seg in segment_paths:
            f.write(f"file '{seg.resolve().as_posix()}'\n")
    cmd = [
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(list_file),
        "-c", "copy",
        "-movflags", "+faststart",
        str(output_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    list_file.unlink(missing_ok=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg concat failed:\n{res.stderr}")


def clean_srt_text(raw: str) -> str:
    s = raw.replace("$", "")
    s = re.sub(r"\\times", "×", s)
    s = re.sub(r"\\cdot", "·", s)
    s = re.sub(r"\\sim", "~", s)
    s = re.sub(r"\\neq", "≠", s)
    s = re.sub(r"\\le", "≤", s)
    s = re.sub(r"\\ge", "≥", s)
    s = re.sub(r"\\perp", "⊥", s)
    s = re.sub(r"\\triangle", "△", s)
    s = re.sub(r"\\angle", "∠", s)
    s = re.sub(r"\\text\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\mathrm\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\d?frac\{([^}]*)\}\{([^}]*)\}", r"(\1)/(\2)", s)
    s = s.replace("{", "").replace("}", "")
    return s


def _fmt_srt_time(sec: float) -> str:
    ms = round(sec * 1000)
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_srt(entries: list[tuple[float, float, str]], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        for idx, (st, et, txt) in enumerate(entries, start=1):
            f.write(f"{idx}\n{_fmt_srt_time(st)} --> {_fmt_srt_time(et)}\n{clean_srt_text(txt)}\n\n")
