"""Render widgets in headless Chromium and report errors.

r2d3 renders inside a shadow root and prints script errors inside the widget
(so they never reach the page's error handler), while errors thrown later in
animation frames only show up as page errors: both are checked.

Usage:
    python tools/render_check.py [--shots DIR] [topic ...]

Renders every call recorded in tests/fixtures/<topic>.json and, with --shots,
saves a screenshot of each. Needs Playwright and its Chromium (pip install
playwright; playwright install chromium); set DDPLOT_BROWSER to the path of
another Chromium-based browser to use that one instead.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "tests"))

from test_payloads import FIXTURES, call, topics  # noqa: E402

from playwright.sync_api import sync_playwright  # noqa: E402

# another Chromium-based browser, used when Playwright's own is not installed
BROWSER = os.environ.get("DDPLOT_BROWSER")


def main(argv):
    shots = None
    if argv[:1] == ["--shots"]:
        shots = argv[1]
        argv = argv[2:]
        os.makedirs(shots, exist_ok=True)
    wanted = argv or topics()
    tmp = tempfile.mkdtemp(prefix="ddplot-render-")
    bad = 0
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(headless=True)
        except Exception:
            if not BROWSER:
                raise SystemExit("Chromium is not installed: run `playwright install chromium`, "
                                 "or set DDPLOT_BROWSER to the path of a Chromium-based browser")
            browser = p.chromium.launch(headless=True, executable_path=BROWSER)
        for topic in wanted:
            with open(os.path.join(FIXTURES, topic + ".json")) as fh:
                calls = json.load(fh)
            for i, c in enumerate(calls):
                label = "%s #%d" % (c["fun"], i + 1)
                try:
                    w = call(c["fun"], c["args"])
                except Exception as e:
                    print("%-26s PYTHON ERROR %s" % (label, e))
                    bad += 1
                    continue
                path = os.path.join(tmp, "%s_%d.html" % (topic, i + 1))
                w.save(path)
                page = browser.new_page(viewport={"width": 960, "height": 600})
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.goto("file://" + path)
                page.wait_for_timeout(2500)
                info = page.evaluate("""() => {
                  const host = document.querySelector('.html-widget');
                  const root = host && host.shadowRoot;
                  if (!root) return {err: 'no shadow root', n: 0};
                  const text = root.textContent || '';
                  const m = text.match(/Error:[^\\n]*/);
                  return {err: m ? m[0].slice(0, 300) : null, n: root.querySelectorAll('*').length};
                }""")
                if shots:
                    page.screenshot(path=os.path.join(shots, "%s_%d.png" % (topic, i + 1)))
                page.close()
                if info["err"] or errors or info["n"] < 5:
                    bad += 1
                    print("%-26s FAIL widget=%s page=%s elements=%d" % (label, info["err"], errors[:2], info["n"]))
                else:
                    print("%-26s ok (%d elements)" % (label, info["n"]))
        browser.close()
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
