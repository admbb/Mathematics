"""Check a project, resume review, or release the already checked edition."""
import argparse
import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from audit_build import fingerprint
from bundle_release import bundle, check_name

ENGINE = Path(__file__).resolve().parent


def current(root, name):
    path = root / "audit/report.json"
    if not path.is_file():
        return False
    report = json.loads(path.read_text("utf8"))
    return (report.get("verified") and all(report[ed]["ok"] for ed in ("student", "teacher"))
            and not report["review"].get("unresolved_pages")
            and report["fingerprint"] == fingerprint(root, name))


def status(root, name):
    index = root / "problem_index.csv"
    items = []
    if index.exists():
        with index.open(encoding="utf-8-sig", newline="") as f:
            items = list(csv.DictReader(f))
    passed = bool(current(root, name))
    info = {
        "project": name, "audited": passed, "problems": len(items),
        "figure_plan": (root / "figure_plan.json").is_file(),
        "pending_labels": [row["problem_id"] for row in items if "labels" in row and row["labels"] not in ("通过", "无需配图")],
        "next": "Review all pages and figures before release" if passed else "Run check",
    }
    info["count_mismatch"] = [row["problem_id"] for row in items
                              if row.get("planned_figures") != row.get("actual_figures")]
    from visual_diff_sheet import pending
    if passed:
        review = json.loads((root / "audit/report.json").read_text("utf8"))["review"]
        info["pending_comparisons"] = pending(root, review.get("comparisons", {}))
    if passed and not info["pending_comparisons"] and not info["pending_labels"] and not info["count_mismatch"]:
        info["next"] = "Release after visual review"
    print(json.dumps(info, ensure_ascii=False, indent=2))
    return info


def run(script, *args):
    subprocess.run([sys.executable, str(ENGINE / script), *map(str, args)], check=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=["status", "check", "release"])
    cli.add_argument("project", type=Path)
    cli.add_argument("--title")
    cli.add_argument("--out", type=Path, default=Path("release_out"))
    cli.add_argument("--cards-edition", choices=["student", "both"], default="student")
    cli.add_argument("--cards-bg", choices=["white", "transparent"], default="white")
    cli.add_argument("--force", action="store_true", help="Replace only after verifying the new ZIP")
    args = cli.parse_args()
    root = args.project.resolve()
    name = root.name
    if not (root / "source/content.tex").is_file() or not name.replace("-", "").replace("_", "").isalnum():
        cli.error("Use a project directory with an identifier name and source/content.tex")
    if args.action == "check":
        (root / "audit/report.json").unlink(missing_ok=True)
        if (root / "build_figures.py").exists():
            run(root / "build_figures.py")
        run("audit_build.py", "--lecture-dir", root, "--name", name, "--verify")
    info = status(root, name)
    if args.action != "release":
        return
    if not info["audited"]:
        cli.error("Missing, failed or stale audit. Run check first.")
    if info["pending_comparisons"]:
        cli.error("Review audit/comparisons and record approval using visual_diff_sheet.py")
    if info["count_mismatch"]:
        cli.error("Review planned and actual figure counts in problem_index.csv.")
    if info["pending_labels"]:
        cli.error("Review pending labels in problem_index.csv.")
    title = args.title or name
    check_name(title)
    if "/" in title or args.out.resolve().is_relative_to(root):
        cli.error("Use a filename title and a release directory outside the project")
    output = args.out / f"{title}_全部成果.zip"
    if output.exists() and not args.force:
        cli.error("Target exists. Use a new version title.")
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        run("package_release.py", "--lecture-dir", root, "--lecture-name", name,
            "--title", title, "--out-dir", folder, "--cards-edition", args.cards_edition,
            "--cards-bg", args.cards_bg)
        with ZipFile(folder / f"{title}_一题一图.zip") as cards:
            expected = info["problems"] * (2 if args.cards_edition == "both" else 1)
            if len(cards.namelist()) != expected:
                cli.error("Card count differs from the final index")
        bundle(folder, [title], output, force=args.force)


if __name__ == "__main__":
    main()
