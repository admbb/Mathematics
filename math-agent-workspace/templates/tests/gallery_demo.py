"""Create a 2/3/4-panel regression project in a new directory."""
import json
from pathlib import Path
import sys

base = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(base / "engine"))
from figure_checks import label_position
from gallery import generate

root = Path(sys.argv[1]).resolve()
root.mkdir(parents=True)
for folder in ("source", "figures", "problems"):
    (root / folder).mkdir()
for ed in ("student", "teacher"):
    original = base / "templates/new_exam_starter/source" / f"{ed}.tex"
    (root / "source" / original.name).write_text(original.read_text("utf8").replace("mode=exam", "mode=lecture"), encoding="utf8")
points = {"A": (0, 0), "B": (4, 0), "C": (0, 3), "H": (1.44, 1.92)}
outer = ["AB", "BC", "CA"]
titles = ["求斜边", "等积求高", "求射影长", "求剩余线段"]
formulas = [r"BC=\sqrt{4^2+3^2}=5", r"AH=\dfrac{4\times3}{5}=\dfrac{12}{5}",
            r"BH=\sqrt{4^2-AH^2}=\dfrac{16}{5}", r"CH=5-\dfrac{16}{5}=\dfrac{9}{5}"]
content = [r"\course{直角三角形}", r"\title{直角三角形的边与高}", r"\makemathtitle"]
specs, groups = {}, {}
for n in (2, 3, 4):
    pid = f"T{n}"
    content += [f"% ---------- {pid} ----------", rf"\input{{../problems/{pid}}}"]
    task = "、".join("$"+s+"$" for s in ("BC", "AH", "BH", "CH")[:n])
    body = rf"""\par\medskip\noindent\problemid{{{pid}}}{pid}　已知 $\angle BAC=90^\circ$，$AB=4$，$AC=3$，
$AH\perp BC$ 于 $H$。依次求 {task}。
\input{{mg-gallery-{pid}}}
"""
    (root / f"problems/{pid}.tex").write_text(body, encoding="utf8")
    steps = []
    groups[pid] = dict(actions=1, parts=n, cases=1, intersections=1, labels=4, aux_circles=0, steps=steps)
    for i, focus in enumerate(["BC", "AH", "BH", "CH"][:n]):
        key = f"{pid}-{i+1}"
        steps.append(dict(id=key, title=titles[i], formula=formulas[i]))
        visible = "ABC" if not i else "ABCH"
        edges = outer if not i else ["AB", "BH", "HC", "CA", "AH"]
        lines = [r"\begin{tikzpicture}[scale=0.78]"]
        for name in visible:
            x, y = points[name]
            lines.append(rf"\coordinate ({name}) at ({x},{y});")
        for a, b in outer:
            lines.append(rf"\draw[geo] ({a})--({b});")
        if i == 2:
            lines.append(r"\draw[aux] (A)--(H);")
        lines.append(rf"\draw[focus] ({focus[0]})--({focus[1]});")
        if i in (1, 2):
            lines.append(r"\mgRightAngle{A}{H}{B}")
        for name in ("BCH" if i == 3 else visible):
            pos = label_position(name, name, points, edges)
            lines.append(rf"\mgPoint[{pos}]{{{name}}}{{{name}}}")
        lines.append(r"\end{tikzpicture}")
        file = f"figures/{key}.tikz.tex"
        (root / file).write_text("\n".join(lines)+"\n", encoding="utf8")
        rules = [["distance", "A", "B", 4], ["distance", "A", "C", 3], ["distance", "B", "C", 5]]
        if i:
            rules += [["perpendicular", "A", "H", "B", "C"], ["distance", "A", "H", 2.4],
                      ["distance", "B", "H", 3.2], ["distance", "C", "H", 1.8]]
        specs[key] = dict(file=file, edition="teacher", width_cm=[3,5], height_cm=[2,4],
                          constraints=rules, links=[list(focus)])
(root / "source/content.tex").write_text("\n".join(content)+"\n", encoding="utf8")
for name, data in (("figure_plan", specs), ("gallery_plan", groups)):
    (root / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8")
(root / "verify_math.py").write_text("""from fractions import Fraction as F
assert 3**2+4**2 == 5**2
h = F(3*4,5)
assert h**2+F(16,5)**2 == 4**2
assert h**2+F(9,5)**2 == 3**2
assert F(16,5)+F(9,5)==5
""", encoding="utf8")
generate(root, specs)
