"""Build static service pages from a CSV.  Usage: python build.py [input.csv] [output_dir]"""
import csv, html, re, sys
from pathlib import Path

ROOT = Path(__file__).parent
FIELDS = ["service_id", "name", "duration_min", "price", "available_slot"]
RULES = {
    "service_id": r"SERVICE-\d{4}",
    "name": r".*\S.*",
    "duration_min": r"[1-9]\d*",
    "price": r"\d+(\.\d{1,2})?",
    "available_slot": r"([01]\d|2[0-3]):[0-5]\d",
}

def load(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            raise ValueError(f"Header must be {FIELDS}, got {reader.fieldnames}")
        rows = list(reader)
    if not rows:
        raise ValueError("No data rows")
    errors, seen = [], set()
    for line, row in enumerate(rows, 2):
        for field, rule in RULES.items():
            if not re.fullmatch(rule, row[field] or ""):
                errors.append(f"line {line}: invalid {field} {row[field]!r}")
        if row["service_id"] in seen:
            errors.append(f"line {line}: duplicate service_id {row['service_id']}")
        seen.add(row["service_id"])
    if errors:
        raise ValueError("; ".join(errors))
    return rows

def page(title, body, css):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><link rel="stylesheet" href="{css}"></head>
<body><a class="skip" href="#main">Skip to content</a>
<main id="main">{body}</main>
<footer><p>Practice project with synthetic data. No real bookings are taken.</p></footer>
</body></html>
"""

def facts(r):
    return (f"<dl><div><dt>Duration</dt><dd>{r['duration_min']} minutes</dd></div>"
            f"<div><dt>Price</dt><dd>{r['price']}</dd></div>"
            f"<div><dt>Available slot</dt><dd>{r['available_slot']}</dd></div></dl>")

def build(source, out):
    rows = load(source)  # validate everything before writing anything
    (out / "services").mkdir(parents=True, exist_ok=True)
    (out / "style.css").write_text((ROOT / "style.css").read_text())
    items = ""
    for r in rows:
        sid, name = r["service_id"], html.escape(r["name"])
        items += f'<li><h2><a href="services/{sid}.html">{name} <small>{sid}</small></a></h2>{facts(r)}</li>\n'
        body = (f'<nav aria-label="Breadcrumb"><a href="../index.html">All services</a></nav>'
                f"<h1>{name}</h1><p>Service ID: {sid}</p>{facts(r)}<p>Currency is not specified in the source data.</p>")
        (out / "services" / f"{sid}.html").write_text(page(f"{name} ({sid})", body, "../style.css"))
    body = (f"<h1>Book a service</h1><p>{len(rows)} services. Currency is not specified in the source data.</p>"
            f'<ul class="services">{items}</ul>')
    (out / "index.html").write_text(page("Services", body, "style.css"))
    return len(rows)

if __name__ == "__main__":
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "input/practice-data.csv"
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "site"
    try:
        print(f"Built {build(src, out)} service pages in {out}")
    except (ValueError, OSError) as e:
        sys.exit(f"Build failed: {e}")
