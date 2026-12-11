"""The widget returned by every chart function.

The chart scripts (``js/``) are wrapped into one ``d3Script`` function and run
by the r2d3 browser runtime (``lib/r2d3-render.js``, from the r2d3 project)
with D3 v6, inside a shadow root.
"""

from __future__ import annotations

import html
import os
import tempfile
import uuid
import webbrowser
from functools import lru_cache
from importlib import resources

from . import _json

__all__ = ["Widget"]

_DEFAULT_THEME = {"background": "#FFFFFF", "foreground": "#000000"}

# Size of a widget shown in a notebook when no width / height is given
# (knitr's default figure size, as for htmlwidgets in R Markdown).
_NOTEBOOK_HEIGHT = 480
# Padding around a widget filling a browser window (htmlwidgets' default).
_BROWSER_PADDING = 40


@lru_cache(maxsize=None)
def _asset(*parts: str) -> str:
    return resources.files("ddplot").joinpath(*parts).read_text(encoding="utf-8")


def _read_script(name: str) -> str:
    text = _asset("js", name)
    if text.endswith("\n"):
        text = text[:-1]
    # readLines() in R drops a final newline and splits on \n, \r\n and \r
    return text.replace("\r\n", "\n").replace("\r", "\n")


def script_wrap(files, container: str = "svg") -> str:
    """Build the script r2d3 runs: the files wrapped into ``d3Script``."""
    contents = "\n\n".join(
        "/* R2D3 Source File:  ddplot/js/" + f + " */\n" + _read_script(f) for f in files
    )
    contents = container + " = d3.select(" + container + ".node());\n" + contents
    return (
        "var d3Script = function(d3, r2d3, data, " + container
        + ", width, height, options, theme, console) {\nthis.d3 = d3;\n\n"
        + contents + "\n};"
    )


_SHIM = r"""
window.HTMLWidgets = window.HTMLWidgets || {};
window.HTMLWidgets.shinyMode = false;
window.HTMLWidgets.dataframeToD3 = window.HTMLWidgets.dataframeToD3 || function(df) {
  var names = [], length;
  for (var name in df) {
    if (df.hasOwnProperty(name)) names.push(name);
    if (typeof(df[name]) !== "object" || typeof(df[name].length) === "undefined") {
      throw new Error("All fields must be arrays");
    } else if (typeof(length) !== "undefined" && length !== df[name].length) {
      throw new Error("All fields must be arrays of the same length");
    }
    length = df[name].length;
  }
  var results = [];
  for (var row = 0; row < length; row++) {
    var item = {};
    for (var col = 0; col < names.length; col++) item[names[col]] = df[names[col]][row];
    results.push(item);
  }
  return results;
};
window.ddplotMount = window.ddplotMount || function(id) {
  var run = function() {
    var el = document.getElementById(id);
    if (!el || el.ddplotWidget) return;
    var x = JSON.parse(document.querySelector('script[data-for="' + id + '"]').textContent);
    var w = new R2D3(el, el.offsetWidth, el.offsetHeight);
    el.ddplotWidget = w;
    w.widgetRender(x);
    var last = [el.offsetWidth, el.offsetHeight];
    var check = function() {
      var now = [el.offsetWidth, el.offsetHeight];
      if (now[0] !== last[0] || now[1] !== last[1]) {
        last = now;
        w.widgetResize(now[0], now[1]);
      }
    };
    if (window.ResizeObserver) new ResizeObserver(check).observe(el);
    else window.addEventListener("resize", check);
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", run);
  else run();
};
"""


def _css_size(v) -> str | None:
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return "%gpx" % v
    v = str(v)
    try:
        return "%gpx" % float(v)
    except ValueError:
        return v


def _px(v) -> float | None:
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip()
    if s.endswith("px"):
        s = s[:-2]
    try:
        return float(s)
    except ValueError:
        return None


class Widget:
    """An interactive D3 chart.

    Displayed automatically in Jupyter (and other notebook front ends that
    render HTML). Elsewhere, use :meth:`show` to open it in a browser or
    :meth:`save` to write a standalone HTML file.

    Attributes
    ----------
    x : dict
        The payload sent to the browser, as built by ``r2d3::r2d3()`` in R:
        ``data``, ``type``, ``container``, ``options``, ``script``,
        ``style``, ``version``, ``theme`` and ``useShadow``.
    width, height
        The size of the widget (pixels or CSS sizes), or ``None`` to use the
        default size.
    """

    def __init__(self, data, scripts, options=None, width=None, height=None,
                 container: str = "svg", name: str = "ddplot"):
        import pandas as pd

        if isinstance(data, pd.DataFrame):
            dtype = "data.frame"
        elif data is None:
            dtype = "NULL"
        elif isinstance(data, dict):
            dtype = "list"
        elif isinstance(data, (list, tuple)):
            dtype = "list"
        elif isinstance(data, str):
            dtype = "character"
        elif isinstance(data, bool):
            dtype = "logical"
        else:
            dtype = "numeric"
        self.scripts = list(scripts)
        self.x = {
            "data": data,
            "type": dtype,
            "container": container,
            "options": options,
            "script": script_wrap(self.scripts, container),
            "style": None,
            "version": 6,
            "theme": {"default": dict(_DEFAULT_THEME), "runtime": None},
            "useShadow": True,
        }
        self.width = width
        self.height = height
        self.name = name

    # ---- payload -----------------------------------------------------------------
    @property
    def options(self) -> dict:
        """The options passed to the chart script."""
        return self.x["options"]

    @property
    def data(self):
        """The data passed to the chart script."""
        return self.x["data"]

    def to_json(self) -> str:
        """The payload as JSON, as sent to the browser."""
        return _json.dumps(self.x)

    # ---- HTML ----------------------------------------------------------------------
    def _head_scripts(self) -> str:
        d3 = _asset("lib", "d3v6.min.js")
        runtime = _asset("lib", "r2d3-render.js")
        return (
            "<script>if (!window.d3v6) {var __ddDefine = window.define; window.define = undefined;\n"
            + d3 + "\nwindow.define = __ddDefine;}</script>\n"
            "<script>if (!window.R2D3) {\n" + runtime + "\nwindow.R2D3 = R2D3;}\n" + _SHIM + "</script>\n"
        )

    def _widget_html(self, style: str, element_id: str | None = None) -> str:
        wid = element_id or ("ddplot-" + uuid.uuid4().hex[:12])
        return (
            '<div id="' + wid + '" class="r2d3 html-widget ddplot" style="' + style + '"></div>\n'
            '<script type="application/json" data-for="' + wid + '">' + self.to_json() + "</script>\n"
            '<script>ddplotMount("' + wid + '");</script>\n'
        )

    def to_html(self, full_html: bool = True, element_id: str | None = None,
                title: str = "ddplot") -> str:
        """The widget as HTML.

        Parameters
        ----------
        full_html : bool
            ``True`` (default) for a standalone page; ``False`` for a fragment
            (a ``<div>`` and its scripts) to embed in a page of your own.
            Fragments carry D3 and the runtime too, which load only once per
            page.
        element_id : str, optional
            The id of the widget element (random by default).
        title : str
            The title of the standalone page.
        """
        w, h = _css_size(self.width), _css_size(self.height)
        if not full_html:
            style = "width:%s;height:%s;position:relative;" % (w or "100%", h or "%dpx" % _NOTEBOOK_HEIGHT)
            return self._head_scripts() + self._widget_html(style, element_id)
        fill = self.width is None and self.height is None
        if fill:
            body_style = "margin:0;padding:%dpx;box-sizing:border-box;height:100%%;" % _BROWSER_PADDING
            style = "width:100%;height:100%;position:relative;"
        else:
            body_style = "margin:0;padding:%dpx;" % _BROWSER_PADDING
            style = "width:%s;height:%s;position:relative;" % (w or "100%", h or "%dpx" % _NOTEBOOK_HEIGHT)
        return (
            "<!DOCTYPE html>\n<html>\n<head>\n<meta charset=\"utf-8\"/>\n"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"/>\n"
            "<title>" + html.escape(title) + "</title>\n"
            "<style>html{height:100%;}body{" + body_style + "background:white;}</style>\n"
            + self._head_scripts()
            + "</head>\n<body>\n"
            + self._widget_html(style, element_id)
            + "</body>\n</html>\n"
        )

    def save(self, path: str | os.PathLike) -> str:
        """Write the widget to a standalone HTML file and return its path."""
        path = os.fspath(path)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(self.to_html())
        return path

    def show(self) -> str:
        """Open the widget in the default web browser (from a temporary file)."""
        fd, path = tempfile.mkstemp(suffix=".html", prefix="ddplot-")
        os.close(fd)
        self.save(path)
        webbrowser.open("file://" + os.path.abspath(path))
        return path

    # ---- notebooks -------------------------------------------------------------------
    def _repr_html_(self) -> str:
        w, h = _css_size(self.width), _css_size(self.height)
        h_px = _px(self.height) or _NOTEBOOK_HEIGHT
        style = "width:%s;height:%s;position:relative;" % (w or "100%", h or "%dpx" % _NOTEBOOK_HEIGHT)
        doc = (
            "<!DOCTYPE html>\n<html>\n<head>\n<meta charset=\"utf-8\"/>\n"
            "<style>html,body{margin:0;padding:0;background:white;overflow:hidden;}</style>\n"
            + self._head_scripts()
            + "</head>\n<body>\n" + self._widget_html(style) + "</body>\n</html>\n"
        )
        iframe_w = w if (w and not w.endswith("%")) else "100%"
        return (
            '<iframe srcdoc="' + html.escape(doc, quote=True) + '" style="width:' + iframe_w
            + ";height:%dpx;border:none;display:block;\" " % (h_px + 4)
            + 'sandbox="allow-scripts allow-same-origin allow-popups allow-downloads"></iframe>'
        )

    def __repr__(self) -> str:
        return "<ddplot.Widget %s>" % self.name
