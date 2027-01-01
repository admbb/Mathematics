import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from text_checks import check_sources, page_checks
from figure_audit import verify_source
from export_problem_cards import extract_problems
from bundle_release import bundle


class Review(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "problems").mkdir()
        self.src = self.root / "problems/test.tex"

    def test_control(self):
        for code in ["\triangle", "\text{x}", "\times", "\tikz", "\to", "\x08", "\x0c"]:
            self.src.write_text(code)
            with self.assertRaises(ValueError):
                check_sources(self.root)
        self.src.write_text(r"\triangle ABC")
        check_sources(self.root)
        (self.root / "gallery_plan.json").write_text(json.dumps({"steps": [{"formula": "\triangle"}]}))
        with self.assertRaises(ValueError):
            check_sources(self.root)

    def test_grade(self):
        self.src.write_text(r"\operatorname{lcm}\mathrm{Rt}\triangle ABC\gcd\sin\cong\tan\cos\sim")
        check_sources(self.root)
        (self.root / "project.json").write_text('{"grade_band":"primary_5a"}')
        with self.assertRaises(ValueError):
            check_sources(self.root)

    def test_fragments(self):
        self.assertFalse(page_checks("ABCD cm dm sin cos weekend")[0])
        for token in ("𝑟𝑖𝑎𝑛𝑔𝑙𝑒ABC", "dfrac", "times", "quad"):
            self.assertTrue(page_checks(token)[0])

    def test_cards(self):
        for skip in (r"\mathneedspace{18\baselineskip}", r"\needspace{3cm}", ""):
            body = "% ---------- K2 ----------\n题尾"+skip+r"\questiongroup*{四、操作题}{}"
            self.assertEqual(extract_problems(body)[1], [("K2", "题尾")])
        self.assertTrue(page_checks("四、 操作题", headings=[])[0])
        self.assertFalse(page_checks("四、 操作题")[0])

    def test_topology(self):
        src = r"""\coordinate (A) at (0,0);\coordinate (E) at (1,0);\coordinate (C) at (0,1);
\draw[geo] (A)--(E);\path[fillA] (C)--(E)--(A)--cycle;\mgDimension{A}{E}{a}"""
        spec = dict(file="problems/test.tex", constraints=[["distance","A","E",1]],
                    solid_links=[["A","E"]], filled_cycles=[["A","C","E"]], dimensions=[["A","E","a"]])
        self.src.write_text(src)
        verify_source(self.root, "F12", spec)
        for a,b in (("geo","aux"), ("fillA","fill=none"), ("{E}{a}","{C}{a}")):
            self.src.write_text(src.replace(a,b))
            with self.assertRaises(ValueError):
                verify_source(self.root, "F12", spec)

    def test_preserve_old_zip(self):
        old = self.root / "final.zip"
        old.write_bytes(b"previous")
        with self.assertRaises(FileExistsError):
            bundle(self.root, ["demo"], old)
        with self.assertRaises(FileNotFoundError):
            bundle(self.root, ["demo"], old, force=True)
        self.assertEqual(old.read_bytes(), b"previous")
