"""Run the validation cases; writes evidence/ and validation-results.csv."""
import csv, subprocess, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent
EV = ROOT / "evidence"
head = "service_id,name,duration_min,price,available_slot\n"
results = []

def record(tid, case, expected, observed, ok, evidence):
    results.append([tid, case, expected, observed, "PASS" if ok else "FAIL", evidence])

def run(tid, case, expected, text, should_pass, message):
    with tempfile.TemporaryDirectory() as d:
        src, out = Path(d) / "in.csv", Path(d) / "out"
        src.write_text(text)
        p = subprocess.run([sys.executable, ROOT / "build.py", src, out], capture_output=True, text=True)
        count = len(list(out.glob("services/*.html")))
    log = f"exit={p.returncode}; pages={count}; {(p.stdout + p.stderr).strip().replace(d, '<temp>')}"
    (EV / f"{tid}.log").write_text(f"INPUT:\n{text}\nRESULT:\n{log}\n")
    ok = (p.returncode == 0) == should_pass and message in log
    record(tid, case, expected, log, ok, f"evidence/{tid}.log")

good = (ROOT / "input/practice-data.csv").read_text()
run("T01", "Normal input", "exit 0 and 24 detail pages", good, True, "pages=24")
run("T02", "Missing or empty input", "build fails, names price, 0 pages", head + "SERVICE-0001,Sample A,84,,11:00\n", False, "pages=0; Build failed: line 2: invalid price")
run("T03", "Constraint violation", "build fails, names duration_min, 0 pages", head + "SERVICE-0001,Sample A,-5,306,11:00\n", False, "pages=0; Build failed: line 2: invalid duration_min")

with sync_playwright() as p:
    b = p.chromium.launch()
    for tid, width, shot in [("T04", 360, "mobile.png"), ("T05", 1280, "desktop.png")]:
        pg = b.new_page(viewport={"width": width, "height": 800})
        pg.goto((ROOT / "site/index.html").resolve().as_uri())
        sw = pg.evaluate("document.documentElement.scrollWidth")
        pg.screenshot(path=EV / shot)
        record(tid, f"Layout at {width}px", "no horizontal scrolling", f"page width {sw}px", sw <= width, f"evidence/{shot}")
    pg.goto((ROOT / "site/index.html").resolve().as_uri())
    pg.keyboard.press("Tab"); first = pg.evaluate("document.activeElement.textContent")
    pg.keyboard.press("Tab"); pg.keyboard.press("Enter"); pg.wait_for_timeout(1000)
    obs = f"first Tab: {first}; then Tab+Enter opened {pg.url.split('/')[-1]}"
    (EV / "T06.log").write_text(obs + "\n")
    record("T06", "Keyboard navigation", "skip link first, then open first service", obs,
           first == "Skip to content" and pg.url.endswith("SERVICE-0001.html"), "evidence/T06.log")
    b.close()

with open(ROOT / "validation-results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
    w.writerows(results)
for r in results:
    print(r[0], r[4], r[3])
