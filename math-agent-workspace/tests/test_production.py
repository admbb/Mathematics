import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from audit_build import contact_sheets, preflight, fingerprint
from export_problem_cards import extract_problems
from student_audit import scan, locate
from export_problem_cards import load_problems, select_problems
from figure_checks import warn_close_points


class ProductionTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "source").mkdir()
        (self.root / "audit").mkdir()
        self.content = self.root / "source/content.tex"

    def test_markers(self):
        text = "% ---------- A1 ----------\ncustom\n% ---------- A2 ----------\nsecond"
        self.assertEqual(extract_problems(text)[1], [("A1", "custom"), ("A2", "second")])
        self.assertEqual(len(extract_problems("\\exampletitle{1}\n\\exercisetitle{2}")[1]), 2)

    def test_verify(self):
        with self.assertRaises(SystemExit):
            preflight(self.root, True)
        script = self.root / "verify_math.py"
        script.write_text("assert False", encoding="utf8")
        with self.assertRaises(SystemExit):
            preflight(self.root, False)
        script.write_text("assert 2+2 == 4", encoding="utf8")
        preflight(self.root, True)

    def test_source(self):
        self.content.write_text(r"% \setminus ➀", encoding="utf8")
        preflight(self.root, False)
        before = fingerprint(self.root, "demo")
        self.content.write_text(r"\setminus ➁", encoding="utf8")
        with self.assertRaisesRegex(SystemExit, "backslash"):
            preflight(self.root, False)
        self.assertNotEqual(before, fingerprint(self.root, "demo"))

    def test_grids(self):
        page = self.root / "page.png"
        Image.new("RGB", (40, 50), "white").save(page)
        contact_sheets([page]*13, self.root)
        self.assertTrue((self.root / "preview_grid_2.png").exists())
        contact_sheets([page], self.root)
        self.assertFalse((self.root / "preview_grid_2.png").exists())

    def test_distance(self):
        self.assertEqual(warn_close_points({"A": (0, 0), "B": (.12, 0),
                                            "C": (.245, 0)}, 2), {"A", "B"})

    def test_incremental(self):
        folder = self.root / "problems"
        folder.mkdir()
        self.content.write_text("".join(
            f"% ---------- {k} ----------\n\\input{{../problems/{k}.tex}}\n"
            for k in ("B3", "B4")), encoding="utf8")
        for key in ("B3", "B4"):
            (folder / f"{key}.tex").write_text(key, encoding="utf8")
        _, items = load_problems(self.content.parent)
        self.assertEqual(select_problems(items, "B4"), [("B4", "B4")])
        self.assertEqual(select_problems(items, "B4,B3"), items)
        with self.assertRaises(ValueError):
            select_problems(items, "B7")

    def test_physical_pages(self):
        self.assertEqual(locate(r"\mgpageentry{A1}{1}\mgpageentry{A2}{2}",
                                ["", ""], ["A1", "A2"]), [1, 2])
        self.assertEqual(locate("", ["A1", "A1"], ["A1"]), [None])

    def test_guard(self):
        cfg = {"answers": {"B3": ["14"]}, "printed_ids": {"B3": "3."}}
        labels = ["B3", "B4"]
        self.assertFalse(scan(["3.求114。B4求14"], labels, [1, 1], cfg))
        self.assertTrue(scan(["3.求14。B4求114"], labels, [1, 1], cfg))
        self.assertTrue(scan(["故选B"], [], [], {}))

    def test_geometry(self):
        from figure_audit import residual, verify_points
        pts = {"A": (0, 0), "B": (4, 0), "M": (2, 0), "C": (2, 3), "D": (2, -3)}
        for rule in [("angle", "A", "M", "C", 90), ("midpoint", "M", "A", "B"),
                     ("reflection", "C", "D", "A", "B"), ("distance", "M", "D", 3),
                     ("perpendicular", "A", "B", "C", "D"), ("parallel", "A", "M", "M", "B")]:
            self.assertAlmostEqual(residual(pts, rule), 0)
        with self.assertRaises(ValueError):
            verify_points(pts, {"constraints": [["reflection", "C", "M", "A", "B"]]})

    def test_missing_link(self):
        from figure_audit import verify_source
        self.content.write_text(r"\coordinate (A) at (0,0);\coordinate (B) at (1,0);", encoding="utf8")
        spec = {"file": "source/content.tex", "constraints": [["distance", "A", "B", 1]],
                "links": [["A", "B"]]}
        with self.assertRaisesRegex(ValueError, "missing link"):
            verify_source(self.root, "fig", spec)

    def test_size_and_edition(self):
        from figure_audit import measurements
        spec = {"P": {"file": "fig.tex", "edition": "teacher",
                      "width_cm": [1, 3], "height_cm": [1, 3]}}
        log = self.root / "source/demo_teacher.mgsize"
        line = "P,../fig.tex,4000000,4000000,8000000"
        log.write_text(line)
        measurements(self.root, "demo", spec)
        log.write_text(line.replace("4000000", "7000000"))
        with self.assertRaisesRegex(ValueError, "outside"):
            measurements(self.root, "demo", spec)
        log.write_text(line)
        (self.root / "source/demo_student.mgsize").write_text(line)
        with self.assertRaisesRegex(ValueError, "editions"):
            measurements(self.root, "demo", spec)

    def test_gallery_thresholds(self):
        from gallery import must_split, render
        base = dict(actions=1, parts=1, cases=1, intersections=7, labels=7, aux_circles=1)
        self.assertFalse(must_split(base))
        for key in base:
            group = dict(base, steps=[])
            group[key] += 1
            self.assertTrue(must_split(group))
            with self.assertRaises(ValueError):
                render(group, {})

    def test_gallery_layout(self):
        from gallery import render
        specs = {str(i): dict(edition="teacher", file=f"{i}.tex") for i in range(5)}
        steps = [dict(id=k, title="step"+k, formula="x="+k) for k in specs]
        group = dict(actions=2, parts=1, cases=1, intersections=4, labels=4, aux_circles=0)
        for n in (2, 3, 4):
            result = render(dict(group, steps=steps[:n]), specs)
            self.assertEqual(result.count(r"\mgPanel"), n)
            self.assertEqual(result.count(r"\par\medskip"), int(n == 4))
        with self.assertRaises(ValueError):
            render(dict(group, steps=steps), specs)
        steps[0]["formula"] = ""
        with self.assertRaises(ValueError):
            render(dict(group, steps=steps[:2]), specs)

    def test_label_sector(self):
        from figure_checks import label_position
        points = {"A": (0, 0), "B": (1, 0), "C": (0, 1)}
        for text, gap in (("A", 1.8), (r"E(D_{1})", 4.5)):
            style = label_position("A", text, points, ["AB", "AC"])
            self.assertIn(f"225.000:{gap}pt", style)
            self.assertNotIn("fill", style)
