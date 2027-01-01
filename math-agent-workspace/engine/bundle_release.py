"""Combine one or more package_release outputs into a single teacher archive."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED


def check_name(name):
    if not name or any(c in name for c in '\\:*?"<>|') or any(
            not part or part.endswith((" ", ".")) for part in name.split("/")):
        raise ValueError(f"Unsafe archive path: {name!r}")


def bundle(folder, titles, output, force=False):
    names = set()
    manifest = ["教师留存。仅向学生分发学生讲义版和已核对的无答案题卡。"]
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists() and not force:
        raise FileExistsError(output)
    with TemporaryDirectory(dir=output.parent) as tmp:
        target = Path(tmp) / "result.zip"
        with ZipFile(target, "w", ZIP_DEFLATED) as dest:
            def add(name, data):
                check_name(name)
                if name.casefold() in names:
                    raise ValueError(f"Duplicate file: {name}")
                names.add(name.casefold())
                dest.writestr(name, data)
                manifest.append(name)

            for i, title in enumerate(titles, 1):
                check_name(title)
                if "/" in title:
                    raise ValueError(title)
                root = f"{i:02d}_{title}/"
                for version in ("教师解析版", "学生讲义版"):
                    pdf = folder / f"{title}_{version}.pdf"
                    data = pdf.read_bytes()
                    if not data.startswith(b"%PDF-"):
                        raise ValueError(pdf)
                    add(root + pdf.name, data)
                for kind in ("完整工程", "一题一图"):
                    with ZipFile(folder / f"{title}_{kind}.zip") as src:
                        files = [f for f in src.infolist() if not f.is_dir()]
                        if not files:
                            raise ValueError(f"Empty archive: {title}_{kind}")
                        if kind == "完整工程":
                            for part in ("tex_core", "engine"):
                                if not any(f.filename.startswith(f"math-project/{part}/") for f in files):
                                    raise ValueError(f"Missing {part}")
                        for f in files:
                            check_name(f.filename)
                            data = src.read(f)
                            if kind == "一题一图" and not data.startswith(b"\x89PNG\r\n\x1a\n"):
                                raise ValueError(f.filename)
                            add(root + kind + "/" + f.filename, data)
            dest.writestr("交付清单.txt", "\n".join(manifest) + "\n")
        with ZipFile(target) as archive:
            if archive.testzip() is not None or len(archive.namelist()) != len(names) + 1:
                raise ValueError("Archive verification failed")
        if force:
            target.replace(output)
        else:
            target.rename(output)
    print(output, len(names), "files + manifest")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, default=Path("release_out"))
    parser.add_argument("--title", action="append", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    bundle(args.dir, args.title, args.out)
