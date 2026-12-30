"""Match physical PDF pages and check extracted student text for answer leaks."""
import csv
import json
import re
import subprocess
import unicodedata


def normalize(text):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", text))


def pdf_pages(path):
    data = subprocess.check_output(["pdftotext", "-enc", "UTF-8", str(path), "-"])
    pages = data.decode("utf8").split("\f")
    if not pages[-1].strip():
        pages.pop()
    return [normalize(re.sub(r"第\s*\d+\s*页\s*共\s*\d+\s*页", "", page)) for page in pages]


def locate(aux, pages, labels):
    entries = re.findall(r"\\mgpageentry\{([^{}]+)\}\{(\d+)\}", aux)
    if entries:
        if [k for k, _ in entries] != labels:
            raise ValueError("problemid order differs from markers")
        ids = [int(n) for _, n in entries]
        if ids != sorted(ids) or min(ids) < 1 or max(ids) > len(pages):
            raise ValueError("Invalid shipout page")
        return ids
    result = []
    for label in labels:
        token = normalize(label.replace("_", ""))
        hits = [i for i, text in enumerate(pages, 1) if token in text]
        result.append(hits[0] if len(hits) == 1 else None)
    return result


def scan(pages, labels, numbers, config):
    errors = []
    forbidden = ["【原卷勘误】", "教师解析版", "参考答案:", "正确答案:", "故选", "【解析】"]
    for n, text in enumerate(pages, 1):
        if not text:
            errors.append(f"p{n}: no extractable student text")
        for term in forbidden + config.get("forbidden", []):
            if normalize(term) in text:
                errors.append(f"p{n}: forbidden {term}")
    answers = config.get("answers", {})
    if not answers:
        return errors
    if set(answers) - set(labels):
        raise ValueError("Unknown problem in student_guard.json")
    if None in numbers:
        return errors + ["Cannot locate answer-check boundaries"]
    text = "\n".join(pages)
    offsets = []
    printed = config.get("printed_ids", {})
    seen = {}
    for label, page in zip(labels, numbers):
        key = normalize(printed.get(label, label))
        matches = list(re.finditer(r"(?<![A-Za-z0-9])"+re.escape(key)+r"(?![A-Za-z0-9])", pages[page-1]))
        occurrence = seen.get((page, key), 0)
        expected = sum(n == page and normalize(printed.get(k, k)) == key
                       for k, n in zip(labels, numbers))
        if not key or len(matches) != expected:
            return errors + [f"p{page}: ambiguous or missing printed ID {label}"]
        offsets.append(sum(len(p)+1 for p in pages[:page-1]) + matches[occurrence].start())
        seen[page, key] = occurrence+1
    if offsets != sorted(offsets):
        return errors + ["Student question order mismatch"]
    offsets.append(len(text))
    for i, label in enumerate(labels):
        body = text[offsets[i]+len(normalize(printed.get(label, label))):offsets[i+1]]
        for answer in answers.get(label, []):
            token = normalize(str(answer))
            pattern = re.escape(token)
            if re.fullmatch(r"-?\d+(?:\.\d+)?", token):
                pattern = r"(?<![\d.])" + pattern + r"(?![\d.])"
            if re.search(pattern, body):
                errors.append(f"{label}: answer signature {token}")
    return errors


def audit(root, name, labels, counts):
    if len(labels) != len(set(labels)) or not labels:
        raise ValueError("Missing or duplicate question markers")
    config = root / "student_guard.json"
    rules = json.loads(config.read_text("utf8")) if config.exists() else {}
    columns = {}
    for ed in ("student", "teacher"):
        job = f"{name}_{ed}"
        pages = pdf_pages(root / "pdf" / f"{job}.pdf")
        if len(pages) != counts[ed]:
            raise ValueError(f"{ed}: page count mismatch")
        aux = (root / "source" / f"{job}.aux").read_text("utf8")
        columns[ed] = locate(aux, pages, labels)
        if ed == "student":
            errors = scan(pages, labels, columns[ed], rules)
    index = root / "problem_index.csv"
    previous = {}
    extra = []
    fields = ["problem_id", "student_page", "teacher_page"]
    if index.exists():
        with index.open(encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            if "problem_id" not in (reader.fieldnames or []):
                raise ValueError("Existing problem_index.csv needs problem_id column")
            extra = [f for f in reader.fieldnames if f not in fields]
            for row in reader:
                key = row["problem_id"]
                if key in previous or key not in labels:
                    raise ValueError(f"Review duplicate or obsolete index row: {key}")
                previous[key] = row
    temp = index.with_suffix(".csv.tmp")
    with temp.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields+extra)
        writer.writeheader()
        for i, key in enumerate(labels):
            row = previous.get(key, {"problem_id": key})
            for ed, values in columns.items():
                row[ed+"_page"] = values[i]
            writer.writerow(row)
    temp.replace(index)
    missing = [k for i, k in enumerate(labels) if any(v[i] is None for v in columns.values())]
    return {"errors": errors, "unresolved_pages": missing,
            "answer_checks": list(rules.get("answers", {})), "problems": len(labels)}
