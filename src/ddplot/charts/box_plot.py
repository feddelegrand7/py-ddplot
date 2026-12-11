from __future__ import annotations

import math

import numpy as np

from .. import _r, _stats
from .._utils import (chart_script, ck_col, ck_colors, ck_df, ck_flag, ck_font,
                      ck_levels, ck_num, ck_string, match_arg)
from .._widget import Widget


def box_plot(
    data,
    y,
    group=None,
    horizontal=False,
    points=("outliers", "all", "none"),
    notch=False,
    mean=True,
    sort=("none", "median", "mean"),
    colors=None,
    box_width=0.6,
    point_radius=3,
    value_format=",.2~f",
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
    grid_col="#ececec",
    width=None,
    height=None,
) -> Widget:
    """Create a box plot

    Draws one box and whiskers per group: the box spans the first to the third
    quartile, the thick line is the median, the whiskers reach the most extreme
    values within 1.5 times the interquartile range, and the points beyond them
    are drawn as outliers. The quartiles are computed with linear interpolation
    between the data points (the default method of ``numpy.quantile()``).

    Parameters
    ----------
    data
        A data frame.
    y
        The name of the numeric column to summarise.
    group
        Optional. The name of a column that splits the data into boxes. The
        categories of a categorical column give the order.
    horizontal
        Boolean. Draw horizontal boxes. Defaults to False.
    points
        Which points to draw: ``"outliers"`` (the default), ``"all"`` (every
        observation, jittered over the box) or ``"none"``.
    notch
        Boolean. Draw notches around the median (roughly a 95 percent interval
        for it). Defaults to False.
    mean
        Boolean. Mark the mean with a diamond. Defaults to True.
    sort
        How to order the boxes: ``"none"`` (the default), ``"median"`` or
        ``"mean"`` (ascending).
    colors
        Optional. Colours of the boxes: one colour, one per group, or a dict
        matched to the groups.
    box_width
        The width of the boxes, as a share of the space of each group (between
        0.1 and 1). Defaults to 0.6.
    point_radius
        The radius of the points in pixels. Defaults to 3.
    value_format
        A d3 format for the values in the tooltips. Defaults to ",.2~f".
    x_title
        Optional. The titles of the axes. By default the value axis is titled
        with ``y`` and the group axis with ``group``.
    y_title
        Optional. The titles of the axes. By default the value axis is titled
        with ``y`` and the group axis with ``group``.
    axis_title_font_size
        The font size of the axis titles. Defaults to 12.
    x_font_size
        The font sizes of the tick labels. Default to 11.
    y_font_size
        The font sizes of the tick labels. Default to 11.
    hover
        Boolean. Show tooltips and highlight on hover. Defaults to True.
    animate
        Boolean. Grow the boxes when the chart is drawn. Defaults to True.
    title
        Optional. The title of the chart.
    title_font_size
        The font size of the title. Defaults to 16.
    font
        The font family. Defaults to "Verdana, Geneva, Tahoma, sans-serif".
    bg_col
        The background colour. Defaults to "white".
    text_col
        The colour of the text and the axes. Defaults to "#333333".
    grid_col
        The colour of the grid lines; ``None`` for none. Defaults to "#ececec".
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
    **Interactions.** Hover a box to see its summary (count, quartiles, mean,
    whiskers and number of outliers) while the other boxes fade, and hover a
    point to see its value. The boxes grow from their median when the chart is
    drawn.
    """
    data = ck_df(data)
    ck_col(data, y, "y", numeric=True)
    ck_col(data, group, "group", null_ok=True)
    points = match_arg(points, ["outliers", "all", "none"], "points")
    sort = match_arg(sort, ["none", "median", "mean"], "sort")
    ck_flag(horizontal, "horizontal")
    ck_flag(notch, "notch")
    ck_flag(mean, "mean")
    ck_flag(hover, "hover")
    ck_flag(animate, "animate")
    ck_num(box_width, "box_width", 0.1, 1)
    ck_num(point_radius, "point_radius", 0)
    ck_string(value_format, "value_format", null_ok=False)
    font = ck_font(font)

    v = _r.as_numeric(_r.col(data, y))
    if group is None:
        g = [y] * len(v)
        levels = [y]
    else:
        gs = _r.col(data, group)
        levels = ck_levels(gs)
        g = _r.as_character(gs)
    keep = np.isfinite(v) & np.array([x is not None for x in g], dtype=bool)

    stats = []
    for lv in levels:
        x = np.sort(np.array([v[i] for i in range(len(v)) if keep[i] and g[i] == lv]))
        n = len(x)
        if n == 0:
            continue
        q = _stats.quantile(x, [0.25, 0.5, 0.75])
        iqr = q[2] - q[0]
        lo = float(np.min(x[x >= q[0] - 1.5 * iqr]))
        hi = float(np.max(x[x <= q[2] + 1.5 * iqr]))
        stats.append({
            "name": lv, "n": n, "min": float(x[0]), "max": float(x[n - 1]),
            "q1": q[0], "median": q[1], "q3": q[2],
            "mean": _stats.mean(x), "lo": lo, "hi": hi, "notch": 1.58 * iqr / math.sqrt(n),
            "out": [float(e) for e in x[(x < lo) | (x > hi)]],
            "values": [float(e) for e in x] if points == "all" else [],
        })
    if not stats:
        raise ValueError("Column '" + y + "' has no finite values")
    if sort != "none":
        stats = [stats[i] for i in _r.order([s[sort] for s in stats])]
    names_kept = [s["name"] for s in stats]
    value_title = x_title if horizontal else y_title
    if value_title is None:
        value_title = y
    group_title = y_title if horizontal else x_title
    if group_title is None:
        group_title = group

    return Widget(
        data=None,
        scripts=chart_script("boxplot.js"),
        width=width,
        height=height,
        name="box_plot",
        options={
            "groups": stats,
            "colors": ck_colors(colors, names_kept),
            "hasGroup": group is not None,
            "horizontal": horizontal,
            "points": points,
            "notch": notch,
            "mean": mean,
            "boxWidth": box_width,
            "pointRadius": point_radius,
            "valueFormat": value_format,
            "valueTitle": value_title,
            "groupTitle": group_title,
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
            "gridCol": grid_col,
        },
    )
