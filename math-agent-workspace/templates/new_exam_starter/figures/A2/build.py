"""Run from the project directory before compiling content.tex."""
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(next(p / "engine" for p in root.parents if (p / "engine/figure_checks.py").exists())))
from figure_audit import plan, verify_points
from figure_checks import warn_close_points

# AB = 4, BC = 3. Choose a non-rectangular representative.
a, b = (0, 0), (4, 0)
d = (1, 8**0.5)
points = dict(A=a, B=b, C=(b[0]+d[0], d[1]), D=d)
verify_points(points, plan(root)["A2-1"])
scale = 0.7
dense = warn_close_points(points, scale)
lines = [rf"\begin{{tikzpicture}}[scale={scale}]"]
for key, (x, y) in points.items():
    lines.append(rf"\coordinate ({key}) at ({x:.8f},{y:.8f});")
lines.append(r"\draw[geo] (A)--(B)--(C)--(D)--cycle;")
for key in points:
    pos = "below" if key in "AB" else "above"
    if key in dense:
        pos += ",mgLabelHalo"
    lines.append(rf"\mgPoint[{pos}]{{{key}}}{{{key}}}")
lines.append(r"\end{tikzpicture}")
out = root / "figures/A2/original.tikz.tex"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text("\n".join(lines)+"\n", encoding="utf8")
