#!/usr/bin/env python3
"""将当前 MathVideo 项目打包为干净可复现交付压缩包（自动剔除 fonts/ 与临时缓存）。"""
import argparse
import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from engine.validator import create_clean_deliverable_zip


def main() -> None:
    parser = argparse.ArgumentParser(description="生成干净的 MathVideo 交付 zip")
    parser.add_argument(
        "--out",
        default=None,
        help="输出 zip 路径（默认写入 output/<lesson_id>_deliverable.zip）",
    )
    args = parser.parse_args()

    series_path = BASE_DIR / "lessons" / "series.json"
    if not series_path.exists():
        series_path = BASE_DIR / "lessons" / "series.template.json"
    series = json.loads(series_path.read_text(encoding="utf-8"))
    lesson_id = series["lessons"][0]["lesson_id"]

    out_zip = Path(args.out) if args.out else (BASE_DIR / "output" / f"{lesson_id}_deliverable.zip")
    res = create_clean_deliverable_zip(BASE_DIR, out_zip)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
