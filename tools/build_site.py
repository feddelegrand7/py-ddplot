"""Build the website (docs/, served by GitHub Pages) from site_examples.py.

Usage:
    python tools/build_site.py [--no-shots]

Writes the live chart pages, their thumbnails and docs/index.html. Needs an
internet connection (some examples read a public CSV) and, for the
thumbnails, Playwright and its Chromium (see render_check.py).
"""

from __future__ import annotations

import ast
import html
import os
import re
import shutil
import sys
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DOCS = os.path.join(ROOT, "docs")
sys.path.insert(0, os.path.join(ROOT, "src"))

import pandas as pd  # noqa: E402

import ddplot  # noqa: E402

IMPORTS = "import pandas as pd\nimport ddplot\n\n"
# Time given to a chart to finish its entrance before its thumbnail is taken.
SETTLE = 3500
# (anim_line_chart: just before its 5 s end, where its script throws an error)
SETTLE_LONG = {"anim_line_chart": 4700, "animated_histogram": 7000, "bar_chart_race": 20000, "line_race": 25000,
               "bubble_race": 7000, "radial_bar_race": 7000, "treemap_race": 7000, "donut_race": 7000}
CLICK_TO_START = {"anim_line_chart", "animated_histogram"}


def examples() -> tuple[dict[str, str], dict[str, str]]:
    """The code and the category of each chart, by function name."""
    with open(os.path.join(HERE, "site_examples.py"), encoding="utf-8") as fh:
        parts = re.split(r"^# (===|%%) (.+)\n", fh.read(), flags=re.M)[1:]
    cells, categories, category = {}, {}, ""
    for kind, name, code in zip(parts[::3], parts[1::3], parts[2::3]):
        if kind == "===":
            category = name
        else:
            cells[name], categories[name] = code.strip(), category
    charts = set(ddplot.__all__) - {"Widget", "flag_countries", "flag_bundeslaender"}
    if set(cells) != charts:
        raise SystemExit("site_examples.py and ddplot differ: %s" % sorted(set(cells) ^ charts))
    return cells, categories


def highlight(code: str) -> str:
    """Python code as HTML, with strings, comments, numbers and calls marked."""
    token = re.compile(r'(?P<s>"[^"]*")|(?P<c>#.*)|(?P<k>\b(?:import|as)\b)|(?P<f>(?<=ddplot\.)\w+)|(?P<n>\b\d[\d.]*\b)')
    out, end = [], 0
    for m in token.finditer(code):
        out += [html.escape(code[end:m.start()]), '<i class="%s">%s</i>' % (m.lastgroup, html.escape(m.group()))]
        end = m.end()
    return "".join(out) + html.escape(code[end:])


def run(code: str) -> ddplot.Widget:
    """Run a cell and return the value of its last expression."""
    tree = ast.parse(code)
    last = ast.Expression(tree.body.pop().value)
    env = {"pd": pd, "ddplot": ddplot}
    exec(compile(tree, "<example>", "exec"), env)
    return eval(compile(last, "<example>", "eval"), env)


def write(path: str, text: str) -> None:
    with open(os.path.join(DOCS, path), "w", encoding="utf-8") as fh:
        fh.write(text)


def build_charts(cells: dict[str, str]) -> None:
    """One live page per chart; D3 and the runtime are shared between them."""
    cached_csv = lru_cache(maxsize=None)(pd.read_csv)
    original, pd.read_csv = pd.read_csv, lambda url: cached_csv(url).copy()
    head = None
    try:
        for name, code in cells.items():
            widget = run(code)
            if head is None:
                head = widget._head_scripts()
                write("ddplot.js", "\n".join(re.findall(r"<script>(.*?)</script>", head, flags=re.S)))
            page = widget.to_html(element_id="chart", title=name)
            page = page.replace(head, '<script src="../ddplot.js"></script>\n')
            page = page.replace("padding:40px", "padding:16px")
            write("charts/%s.html" % name, page)
    finally:
        pd.read_csv = original


def build_thumbnails(cells: dict[str, str]) -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("DDPLOT_BROWSER"))
        for name in cells:
            page = browser.new_page(viewport={"width": 520, "height": 520})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto("file://" + os.path.join(DOCS, "charts", name + ".html"))
            if name in CLICK_TO_START:
                page.wait_for_timeout(500)
                page.mouse.click(260, 260)
            page.wait_for_timeout(SETTLE_LONG.get(name, SETTLE))
            text = page.evaluate("document.querySelector('#chart').shadowRoot.textContent")
            if errors or "Error:" in text:
                raise SystemExit("%s does not draw: %s" % (name, errors or text[:300]))
            page.screenshot(path=os.path.join(DOCS, "thumbnails", name + ".jpg"), type="jpeg", quality=85)
            page.close()
            print(name)
        browser.close()


def build_index(cells: dict[str, str], categories: dict[str, str]) -> None:
    names = list(dict.fromkeys(categories.values()))
    chips = "\n".join(
        '<button class="chip c%d" data-category="%d" aria-pressed="false">%s</button>' % (i, i, html.escape(name))
        for i, name in enumerate(names)
    )
    tiles = "\n".join(
        '<a class="tile c{2}" id="{0}" href="charts/{0}.html" data-category="{2}">'
        '<img src="thumbnails/{0}.jpg" alt="" width="520" height="520" loading="lazy">'
        "<span>{0}</span><template>{1}</template></a>".format(
            name, highlight(IMPORTS + code), names.index(categories[name]))
        for name, code in cells.items()
    )
    with open(os.path.join(HERE, "site_template.html"), encoding="utf-8") as fh:
        page = fh.read()
    write("index.html", page.replace("{{chips}}", chips).replace("{{tiles}}", tiles))


def main(argv: list[str]) -> None:
    cells, categories = examples()
    shots = "--no-shots" not in argv
    for folder in ["charts"] + ["thumbnails"] * shots:
        shutil.rmtree(os.path.join(DOCS, folder), ignore_errors=True)
        os.makedirs(os.path.join(DOCS, folder))
    write(".nojekyll", "")
    build_charts(cells)
    if shots:
        build_thumbnails(cells)
    build_index(cells, categories)


if __name__ == "__main__":
    main(sys.argv[1:])
