"""Check unescaped control sequences and grade-specific notation."""
import json
import re
import subprocess
import unicodedata

BAD = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]|\t(?:riangle|ext|imes|ikz|o(?![a-z]))")
PRIMARY = re.compile(r"(?:\\mathrm\s*\{\s*Rt\s*\}|Rt\s*\\triangle|\\operatorname\s*\{\s*lcm\s*\}|\\(?:gcd|sim|cong|sin|cos|tan|rtri)\b)")
FRAGMENT = re.compile(r"riangle|dfrac|tfrac|frac|times|quad|sqrt|begin|end|tikz|operatorname|mathrm|mathbb|overline|rightarrow|textbf|left|right|cdot|angle|leqslant|geqslant")
ALLOW = {"sin", "cos", "tan", "cm", "dm", "ABCD"}


def config(root):
    path = root / "project.json"
    return json.loads(path.read_text("utf8")) if path.exists() else {}


def check_sources(root):
    settings = config(root)
    issues, warnings = [], []

    def inspect(value, loc):
        if isinstance(value, dict):
            for key, item in value.items():
                inspect(item, f"{loc}.{key}")
        elif isinstance(value, list):
            for i, item in enumerate(value):
                inspect(item, f"{loc}[{i}]")
        elif isinstance(value, str):
            for match in BAD.finditer(value):
                issues.append(f"{loc}: damaged escape {match[0]!r}")
            if settings.get("grade_band", "").startswith("primary"):
                for match in PRIMARY.finditer(value):
                    warnings.append(f"{loc}: {match[0]}")

    for folder in ("source", "problems", "figures"):
        for p in (root / folder).rglob("*"):
            if p.suffix not in {".tex", ".sty", ".tikz"} or p.name.startswith(("cards_", "mg-gallery-")):
                continue
            for i, line in enumerate(p.read_text("utf8").split("\n"), 1):
                inspect(re.split(r"(?<!\\)%", line)[0], f"{p.relative_to(root)}:{i}")
    path = root / "gallery_plan.json"
    if path.exists():
        raw = path.read_text("utf8")
        inspect(json.loads(raw), path.name)
    if issues:
        raise ValueError("\n".join(issues))
    if warnings:
        print("[GRADE WARNING]\n" + "\n".join(warnings))
        if settings.get("grade_policy", "error") != "warn":
            raise ValueError("Replace out-of-band notation before compiling")
    return warnings


def page_checks(text, allowed=(), headings=None):
    text = unicodedata.normalize("NFKC", text)
    words = re.findall(r"[A-Za-z]{4,}", text)
    unknown = [w for w in words if w not in ALLOW and w not in allowed and not w.isupper()]
    errors = [w for w in unknown if FRAGMENT.fullmatch(w) or re.search(r"riangle|dfrac|times|quad|mathrm|operatorname|overline|sqrt", w)]
    flat = re.sub(r"\s+", "", text)
    for title in headings or ():
        title = re.sub(r"\s+", "", unicodedata.normalize("NFKC", title))
        if title and title in flat:
            errors.append(title)
    if headings is not None:
        errors.extend(re.findall(r"[一二三四五六七八九十]+、(?:单项选择|多项选择|选择|填空|判断|操作|计算|解答|应用|综合)题", flat))
    return errors, sorted(set(unknown)-set(errors))


def check_pdf(path, settings, headings=None):
    data = subprocess.check_output(["pdftotext", "-layout", "-enc", "UTF-8", str(path), "-"])
    issues, candidates = [], []
    for page, text in enumerate(data.decode("utf8").split("\f"), 1):
        errors, words = page_checks(text, settings.get("allow_words", []), headings)
        issues.extend(f"{path.name} p{page}: {word}" for word in errors)
        candidates.extend(f"{path.name} p{page}: {word}" for word in words)
    if issues:
        raise ValueError("\n".join(issues))
    return candidates
