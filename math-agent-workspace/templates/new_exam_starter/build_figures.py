"""Build all figures or selected problem IDs."""
import argparse
import subprocess
import sys
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--only")
args = parser.parse_args()
scripts = sorted((Path(__file__).resolve().parent / "figures").glob("*/build.py"))
if args.only:
    wanted = {key.strip() for key in args.only.split(",")}
    scripts = [s for s in scripts if s.parent.name in wanted]
    if wanted != {s.parent.name for s in scripts}:
        parser.error("Missing figure module for requested ID")
for script in scripts:
    subprocess.run([sys.executable, str(script)], cwd=script.parent, check=True)
