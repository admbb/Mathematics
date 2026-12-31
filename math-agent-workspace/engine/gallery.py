"""Generate teacher-only grids from explicit per-question reasoning plans."""
import json
import re


def must_split(data):
    thresholds = {"actions": 2, "parts": 2, "cases": 2, "intersections": 8,
                  "labels": 8, "aux_circles": 2}
    for k in thresholds:
        if type(data.get(k)) is not int or data[k] < 0:
            raise ValueError(f"Missing or invalid count: {k}")
    return any(data[k] >= n for k, n in thresholds.items())


def render(group, specs):
    required = must_split(group)
    steps = group["steps"]
    if not required and not steps:
        return ""
    if not 2 <= len(steps) <= 4:
        raise ValueError("Expected 2-4 teaching panels")
    cols = 3 if len(steps) == 3 else 2
    width = "0.316" if cols == 3 else "0.48"
    lines = [r"\begin{teacheronly}", r"\begin{stepgallery}"]
    keys, titles = set(), set()
    for i, step in enumerate(steps):
        key, title, formula = (step[k].strip() for k in ("id", "title", "formula"))
        if not title or not formula or key in keys or title in titles:
            raise ValueError(f"{key}: unique step, title and formula required")
        if specs[key]["edition"] != "teacher":
            raise ValueError(f"{key}: teacher-only figure required")
        keys.add(key)
        titles.add(title)
        if i:
            lines.append(r"\par\medskip\noindent%" if i % cols == 0 else r"\hfill%")
        path = specs[key]["file"]
        lines.append(rf"\mgPanel{{{width}}}{{{key}}}{{../{path}}}{{{i+1}．{title}}}{{{formula}}}%")
    return "\n".join(lines + [r"\end{stepgallery}", r"\end{teacheronly}", ""])


def generate(root, specs, only=None, problem_ids=None):
    path = root / "gallery_plan.json"
    if not path.exists():
        return
    groups = json.loads(path.read_text("utf8"))
    if problem_ids is not None and set(groups) != set(problem_ids):
        raise ValueError(f"Gallery plan and question IDs differ: {set(groups) ^ set(problem_ids)}")
    for pid, group in groups.items():
        if only and pid not in only:
            continue
        if not re.fullmatch(r"[\w-]+", pid):
            raise ValueError(pid)
        content = render(group, specs)
        if content:
            for step in group["steps"]:
                key = step["id"]
                source = (root / specs[key]["file"]).resolve()
                if not source.is_relative_to(root.resolve()):
                    raise ValueError(key)
                text = re.sub(r"(?<!\\)%.*", "", source.read_text("utf8"))
                if len(re.findall(r"\\mgPoint\b|\\node\s*\[\s*mgLabel", text)) > 7:
                    raise ValueError(f"{key}: too many visible labels")
                if not re.search(r"\\(?:draw|path|filldraw)\[[^\]]*\bfocus\b", text):
                    raise ValueError(f"{key}: missing focus")
                if re.search(r"\\(?:node|mgPoint)\[[^\]]*fill\s*=\s*white", text):
                    raise ValueError(f"{key}: white label background")
        (root / "source" / f"mg-gallery-{pid}.tex").write_text(content, encoding="utf8")
