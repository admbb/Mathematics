"""Pair original crops with regions from the actual output PDF."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageOps

if __package__:
    from .text_checks import config
else:
    from text_checks import config


def crop(path, page, box):
    if path.suffix.lower() == ".pdf":
        with TemporaryDirectory() as temp:
            prefix = Path(temp) / "page"
            subprocess.run(["pdftoppm", "-png", "-singlefile", "-f", str(page), "-l", str(page),
                            "-r", "160", str(path), str(prefix)], check=True)
            with Image.open(prefix.with_suffix(".png")) as im:
                image = im.convert("RGB")
    else:
        with Image.open(path) as im:
            image = ImageOps.exif_transpose(im).convert("RGB")
    x, y, u, v = box
    if not (0 <= x < u <= 1 and 0 <= y < v <= 1):
        raise ValueError(f"Invalid fractional crop {box}")
    return image.crop((round(x*image.width), round(y*image.height),
                       round(u*image.width), round(v*image.height)))


def build(root, name):
    pairs = config(root).get("comparisons", [])
    if not pairs:
        return {}
    folder = root / "audit/comparisons"
    folder.mkdir(parents=True, exist_ok=True)
    with (root / "problem_index.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = {row["problem_id"]: row for row in csv.DictReader(f)}
    evidence = {}
    for item in pairs:
        key = item["id"]
        pid = item["problem"]
        ed = item.get("edition", "student")
        if not re.fullmatch(r"[\w-]+", key) or key in evidence or ed not in ("student", "teacher"):
            raise ValueError(key)
        source = (root / item["original"]).resolve()
        if not source.is_relative_to(root.resolve()):
            raise ValueError("Store original crops in the project")
        left = crop(source, item.get("original_page", 1), item.get("original_box", [0,0,1,1]))
        page = int(item.get("page") or rows[pid][ed+"_page"])
        right = crop(root / "pdf" / f"{name}_{ed}.pdf", page, item["box"])
        sheet = Image.new("RGB", (1800, 970), "#edf1f5")
        draw = ImageDraw.Draw(sheet)
        for i, image in enumerate((left, right)):
            image = ImageOps.contain(image, (874, 892), Image.Resampling.LANCZOS)
            sheet.paste(image, (900*i+(900-image.width)//2, 52+(900-image.height)//2))
            draw.text((900*i+18, 15), "ORIGINAL" if not i else f"REDRAW  /  {ed}  p.{page}",
                      fill="#183752", font_size=22)
        out = folder / f"{key}.png"
        sheet.save(out)
        evidence[key] = {"problem": pid, "page": page, "sha256": hashlib.sha256(out.read_bytes()).hexdigest()}
    return evidence


def pending(root, records):
    approval = root / "audit/comparison_review.json"
    done = json.loads(approval.read_text("utf8")) if approval.exists() else {}
    result = []
    for key, entry in records.items():
        sheet = root / "audit/comparisons" / f"{key}.png"
        if (not sheet.is_file() or hashlib.sha256(sheet.read_bytes()).hexdigest() != entry["sha256"]
                or done.get(key) != entry["sha256"]):
            result.append(key)
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("project", type=Path)
    cli.add_argument("--approve", help="Comma-separated IDs after checking the images")
    args = cli.parse_args()
    root = args.project.resolve()
    if args.approve:
        audit = root / "audit"
        from audit_build import fingerprint
        report = json.loads((audit / "report.json").read_text("utf8"))
        if report["fingerprint"] != fingerprint(root, root.name):
            cli.error("Project changed. Run workflow.py check again.")
        records = report["review"]["comparisons"]
        path = audit / "comparison_review.json"
        approved = json.loads(path.read_text("utf8")) if path.exists() else {}
        for key in args.approve.split(","):
            key = key.strip()
            if key not in records:
                cli.error(f"Unknown comparison: {key}")
            digest = hashlib.sha256((audit / "comparisons" / f"{key}.png").read_bytes()).hexdigest()
            if digest != records[key]["sha256"]:
                raise ValueError(f"{key}: sheet modified")
            approved[key] = digest
        path.write_text(json.dumps(approved, ensure_ascii=False, indent=2), encoding="utf8")
        print("Pending:", pending(root, records))
    else:
        print(build(root, root.name))
