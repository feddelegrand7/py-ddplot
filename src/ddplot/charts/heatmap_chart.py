from __future__ import annotations

import numpy as np
import pandas as pd

from .. import _r, _stats
from .._utils import (chart_script, ck_col, ck_df, ck_flag, ck_font, ck_levels,
                      ck_num, ck_string, match_arg)
from .._widget import Widget

_FUNS = {
    "sum": _r.fsum,
    "mean": _stats.mean,
    "median": _stats.median,
    "min": lambda x: float(min(x)),
    "max": lambda x: float(max(x)),
}


def heatmap_chart(
    data,
    x,
    y,
    value=None,
    aggregate=("sum", "mean", "median", "min", "max"),
    colors=None,
    midpoint=None,
    cluster=False,
    show_values=None,
    value_format=",.2~f",
    cell_gap=1,
    cell_radius=2,
    na_col="#f2f2f2",
    legend=True,
    x_title=None,
    y_title=None,
    axis_title_font_size=12,
    x_font_size=11,
    y_font_size=11,
    hover=True,
    animate=True,
    title=None,
    title_font_size=16,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    text_col="#333333",
    width=None,
    height=None,
) -> Widget:
    """Create a heatmap

    Draws a grid of coloured cells, one per combination of two categorical
    columns, coloured by a value (or by the number of rows when ``value`` is
    ``None``). Rows sharing the same pair are aggregated. With a ``midpoint``,
    the colours diverge around it (useful for correlations or changes); with
    ``cluster = True``, the rows and the columns are reordered by hierarchical
    clustering so that similar ones sit together.

    Parameters
    ----------
    data
        A data frame.
    x
        The names of the columns giving the columns and the rows of the grid.
        The categories of a categorical column give the order.
    y
        The names of the columns giving the columns and the rows of the grid.
        The categories of a categorical column give the order.
    value
        Optional. The name of a numeric column giving the colour. When
        ``None``, cells count the rows of each pair.
    aggregate
        How to combine several rows of the same pair: ``"sum"`` (the default),
        ``"mean"``, ``"median"``, ``"min"`` or ``"max"``.
    colors
        The colour ramp, from low to high (two colours or more). By default a
        light to dark blue ramp, or red - white - blue with a ``midpoint``.
    midpoint
        Optional. A value at the centre of a diverging colour ramp (e.g. 0 for
        correlations). The ramp is symmetric around it.
    cluster
        Boolean. Reorder the rows and columns by hierarchical clustering
        (complete linkage). Defaults to False.
    show_values
        Boolean. Write the values in the cells. By default they are shown when
        the cells are large enough.
    value_format
        A d3 format for the values. Defaults to ",.2~f".
    cell_gap
        The gap between cells in pixels. Defaults to 1.
    cell_radius
        The corner radius of the cells in pixels. Defaults to 2.
    na_col
        The colour of missing pairs. Defaults to "#f2f2f2".
    legend
        Boolean. Show the colour legend. Defaults to True.
    x_title
        Optional. The titles of the axes.
    y_title
        Optional. The titles of the axes.
    axis_title_font_size
        The font size of the axis titles. Defaults to 12.
    x_font_size
        The font sizes of the labels. Default to 11.
    y_font_size
        The font sizes of the labels. Default to 11.
    hover
        Boolean. Show tooltips and highlight on hover. Defaults to True.
    animate
        Boolean. Fade the cells in when the chart is drawn. Defaults to True.
    title
        Optional. The title of the chart.
    title_font_size
        The font size of the title. Defaults to 16.
    font
        The font family. Defaults to "Verdana, Geneva, Tahoma, sans-serif".
    bg_col
        The background colour. Defaults to "white".
    text_col
        The colour of the text. Defaults to "#333333".
    width
        Optional. The size of the chart.
    height
        Optional. The size of the chart.

    Returns
    -------
    ddplot.Widget
        An r2d3 htmlwidget.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.

    Notes
    -----
    **Interactions.** Hover a cell to see its value, outline it, highlight its
    row and column labels and mark it on the colour legend. Cells fade in
    diagonally when the chart is drawn.
    """
    data = ck_df(data)
    ck_col(data, x, "x")
    ck_col(data, y, "y")
    ck_col(data, value, "value", numeric=True, null_ok=True)
    aggregate = match_arg(aggregate, ["sum", "mean", "median", "min", "max"], "aggregate")
    if midpoint is not None:
        ck_num(midpoint, "midpoint")
    for a, val in (("cluster", cluster), ("legend", legend), ("hover", hover), ("animate", animate)):
        ck_flag(val, a)
    if show_values is not None:
        ck_flag(show_values, "show_values")
    ck_num(cell_gap, "cell_gap", 0)
    ck_num(cell_radius, "cell_radius", 0)
    ck_string(value_format, "value_format", null_ok=False)
    font = ck_font(font)
    if colors is None:
        colors = ["#eef3fb", "#97bbf5", "#4269d0", "#1c2e6b"] if midpoint is None else \
                 ["#c4352b", "#ff9a85", "#f7f7f7", "#97bbf5", "#2b4fb0"]
    colors = _r.as_vec(colors)
    if not all(isinstance(c, str) for c in colors) or len(colors) < 2:
        raise ValueError("'colors' must have two colours or more")

    xv = _r.col(data, x)
    yv = _r.col(data, y)
    vv = np.ones(len(data)) if value is None else _r.as_numeric(_r.col(data, value))
    keep = ~_r.na_mask(xv) & ~_r.na_mask(yv) & np.isfinite(vv)
    if not keep.any():
        raise ValueError("'data' has no complete rows")
    xk, yk = _r.sub(xv, keep), _r.sub(yv, keep)
    x_lev = ck_levels(xk)
    y_lev = ck_levels(yk)
    fun = _r.fsum if value is None else _FUNS[aggregate]
    xs, ys = _r.as_character(xk), _r.as_character(yk)
    cells = _r.aggregate({"v": vv[keep]}, {"x": xs, "y": ys}, fun)
    cells["n"] = _r.aggregate({"n": vv[keep]}, {"x": xs, "y": ys}, len)["n"]
    if cluster and len(x_lev) > 2 and len(y_lev) > 2:
        mat = np.zeros((len(y_lev), len(x_lev)))
        ypos = {lv: i for i, lv in enumerate(y_lev)}
        xpos = {lv: i for i, lv in enumerate(x_lev)}
        for cx, cy, cv in zip(cells["x"], cells["y"], cells["v"]):
            mat[ypos[cy], xpos[cx]] = cv
        y_lev = [y_lev[i] for i in _stats.hclust_order(_stats.dist(mat))]
        x_lev = [x_lev[i] for i in _stats.hclust_order(_stats.dist(mat.T))]
    xpos = {lv: i for i, lv in enumerate(x_lev)}
    ypos = {lv: i for i, lv in enumerate(y_lev)}
    frame = pd.DataFrame({
        "i": [xpos[c] for c in cells["x"]],
        "j": [ypos[c] for c in cells["y"]],
        "v": cells["v"],
        "n": cells["n"],
    })

    return Widget(
        data=frame,
        scripts=chart_script("heatmapchart.js"),
        width=width,
        height=height,
        name="heatmap_chart",
        options={
            "xLevels": x_lev,
            "yLevels": y_lev,
            "valueName": "Count" if value is None else value,
            "showCount": value is not None and any(n > 1 for n in cells["n"]),
            "aggregate": aggregate,
            "colors": colors,
            "midpoint": midpoint,
            "showValues": show_values,
            "valueFormat": value_format,
            "cellGap": cell_gap,
            "cellRadius": cell_radius,
            "naCol": na_col,
            "legend": legend,
            "xtitle": x_title,
            "ytitle": y_title,
            "axisTitleFontSize": axis_title_font_size,
            "xFontSize": x_font_size,
            "yFontSize": y_font_size,
            "hover": hover,
            "animate": animate,
            "title": title,
            "titleFontSize": title_font_size,
            "font": font,
            "bgcol": bg_col,
            "textCol": text_col,
        },
    )
