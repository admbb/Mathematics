"""Validate declared Cartesian constructions and LuaLaTeX box measurements."""
import json
import math
import re


def plan(root):
    path = root / "figure_plan.json"
    return json.loads(path.read_text("utf8")) if path.exists() else {}


def residual(points, rule):
    kind, *args = rule
    def vector(a, b):
        return tuple(y-x for x, y in zip(points[a], points[b]))
    if kind == "distance":
        a, b, length = args
        return math.dist(points[a], points[b]) - length
    if kind == "midpoint":
        m, a, b = args
        return math.dist(points[m], [(x+y)/2 for x, y in zip(points[a], points[b])])
    if kind == "reflection":
        a, b, c, d = args
        x, y = vector(c, d)
        length = math.hypot(x, y)
        u, v = vector(c, a)
        t = (x*u + y*v)/(length*length)
        return math.dist(vector(c, b), (2*t*x-u, 2*t*y-v))
    if kind == "angle":
        a, b, c, degrees = args
        x, y = vector(b, a)
        u, v = vector(b, c)
        if not math.hypot(x, y)*math.hypot(u, v):
            raise ValueError("Undefined angle")
        return math.degrees(math.atan2(abs(x*v-y*u), x*u+y*v)) - degrees
    if kind not in ("perpendicular", "parallel"):
        raise ValueError(f"Unsupported constraint: {kind}")
    a, b, c, d = args
    x, y = vector(a, b)
    u, v = vector(c, d)
    return (x*u+y*v if kind == "perpendicular" else x*v-y*u)/(math.hypot(x, y)*math.hypot(u, v))


def verify_points(points, spec):
    results = []
    for rule in spec["constraints"]:
        error = residual(points, rule)
        if not math.isfinite(error) or abs(error) > 1e-5:
            raise ValueError(f"{rule}: residual {error}")
        results.append({"rule": rule, "residual": error})
    return results


def verify_source(root, key, spec):
    path = (root / spec["file"]).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError(f"{key}: outside project")
    text = re.sub(r"(?<!\\)%.*", "", path.read_text("utf8"))
    if re.search(r"\\(?:resizebox|scalebox)\b|transform canvas", text):
        raise ValueError(f"{key}: do not scale the finished figure")
    points = {}
    for name, x, y in re.findall(r"\\coordinate\s*\(([^)]+)\)\s*at\s*\(([-+.\deE]+),\s*([-+.\deE]+)\)", text):
        if name in points:
            raise ValueError(f"{key}: duplicate point {name}")
        points[name] = float(x), float(y)
    edges = set()
    for draw in re.findall(r"\\draw(?:\[[^\]]*\])?\s*([^;]+);", text):
        parts = re.split(r"\s*--\s*", draw.strip())
        if parts[-1] == "cycle":
            parts[-1] = parts[0]
        for a, b in zip(parts, parts[1:]):
            edges.add(frozenset((a, b)))
    for a, b in spec.get("links", []):
        if frozenset((f"({a})", f"({b})")) not in edges:
            raise ValueError(f"{key}: missing link {a}-{b}")
    if not spec["constraints"]:
        raise ValueError(f"{key}: empty constraints")
    return verify_points(points, spec)


def measurements(root, name, specs):
    result = {}
    for ed in ("student", "teacher"):
        log = root / "source" / f"{name}_{ed}.mgsize"
        seen = {}
        for line in log.read_text("utf8").splitlines() if log.exists() else []:
            key, file, width, height, available = line.split(",")
            if key in seen or key not in specs:
                raise ValueError(f"{ed}: duplicate or undeclared figure {key}")
            spec = specs[key]
            if (root / "source" / file).resolve() != (root / spec["file"]).resolve():
                raise ValueError(f"{key}: source mismatch")
            if int(width) > int(available):
                raise ValueError(f"{key}: wider than column")
            seen[key] = {}
            for dim, raw in (("width_cm", width), ("height_cm", height)):
                cm = int(raw)*2.54/(65536*72.27)
                low, high = spec[dim]
                if not 0 < low <= cm <= high:
                    raise ValueError(f"{ed} {key}: {dim}={cm:.3f} outside {low}..{high}")
                seen[key][dim] = round(cm, 4)
        expected = {k for k, s in specs.items() if s["edition"] in ("both", ed)}
        if set(seen) != expected or any(s["edition"] not in ("both", "teacher", "student") for s in specs.values()):
            raise ValueError(f"{ed}: check figure editions {set(seen) ^ expected}")
        result[ed] = seen
    return result
