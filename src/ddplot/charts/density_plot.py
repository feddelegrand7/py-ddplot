from __future__ import annotations

import math

import numpy as np

from .. import _r, _stats
from .._utils import (chart_script, ck_col, ck_colors, ck_df, ck_flag, ck_font,
                      ck_levels, ck_num, ck_string, match_arg)
from .._widget import Widget


def density_plot(
    data,
    x,
    group=None,
    bandwidth="nrd0",
    adjust=1,
    position=("identity", "stack", "fill"),
    stat=("none", "mean", "median"),
    rug=None,
    colors=None,
    fill_opacity=0.35,
    line_width=2,
    value_format=",.2~f",
    x_title=None,
    y_title=None,
    axis_title_font_size=12,
    x_font_size=11,
    y_font_size=11,
    legend=True,
    legend_font_size=11,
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
    """Create a density plot

    Draws a smooth estimate of the distribution of a numeric variable, one
    curve per group, overlapping or stacked. The densities are kernel density
    estimates computed in Python before drawing.

    Parameters
    ----------
    data
        A data frame.
    x
        The name of the numeric column.
    group
        Optional. The name of a column that splits the data into curves. The
        categories of a categorical column give the order.
    bandwidth
        Optional. The smoothing bandwidth, a number or the name of a bandwidth
        rule: ``"nrd0"`` (Silverman's rule of thumb), ``"nrd"`` (Scott's
        variation), ``"ucv"`` or ``"bcv"`` (unbiased or biased
        cross-validation), ``"SJ"`` (Sheather and Jones). Defaults to
        ``"nrd0"``.
    adjust
        A multiplier of the bandwidth: values above 1 give smoother curves.
        Defaults to 1.
    position
        ``"identity"`` (the default) draws the curves on top of each other,
        ``"stack"`` stacks them (each curve weighted by the size of its group)
        and ``"fill"`` shows the share of each group at every value.
    stat
        Optional reference lines per curve: ``"none"`` (the default),
        ``"mean"`` or ``"median"``.
    rug
        Boolean. Draw the observations as small ticks along the axis. Defaults
        to True when there are at most 1000 of them.
    colors
        Optional. Colours of the curves: one per group, or a dict matched to
        the groups.
    fill_opacity
        The opacity of the areas. Defaults to 0.35.
    line_width
        The width of the curves. Defaults to 2.
    value_format
        A d3 format for the x values in the tooltip. Defaults to ",.2~f".
    x_title
        Optional. The titles of the axes. The x axis is titled with ``x`` by
        default.
    y_title
        Optional. The titles of the axes. The x axis is titled with ``x`` by
        default.
    axis_title_font_size
        The font size of the axis titles. Defaults to 12.
    x_font_size
        The font sizes of the tick labels. Default to 11.
    y_font_size
        The font sizes of the tick labels. Default to 11.
    legend
        Boolean. Show a legend when there are groups. Defaults to True.
    legend_font_size
        The font size of the legend. Defaults to 11.
    hover
        Boolean. Show the guide and the tooltip. Defaults to True.
    animate
        Boolean. Let the curves rise when the chart is drawn. Defaults to True.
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
    **Interactions.** Move the mouse over the chart: a vertical guide follows
    it and the tooltip gives the density of every group at that value. Click a
    group in the legend to hide or show it. The curves rise from the axis when
    the chart is drawn.
    """
    data = ck_df(data)
    ck_col(data, x, "x", numeric=True)
    ck_col(data, group, "group", null_ok=True)
    position = match_arg(position, ["identity", "stack", "fill"], "position")
    stat = match_arg(stat, ["none", "mean", "median"], "stat")
    ck_num(adjust, "adjust", 0.01)
    ck_num(fill_opacity, "fill_opacity", 0, 1)
    ck_num(line_width, "line_width", 0)
    for a, val in (("legend", legend), ("hover", hover), ("animate", animate)):
        ck_flag(val, a)
    ck_string(value_format, "value_format", null_ok=False)
    font = ck_font(font)
    if not (_r.is_number(bandwidth) and bandwidth > 0) and \
            not (isinstance(bandwidth, str) and bandwidth in ("nrd0", "nrd", "ucv", "bcv", "SJ")):
        raise ValueError("'bandwidth' must be a positive number or one of 'nrd0', 'nrd', 'ucv', 'bcv', 'SJ'")

    v = _r.as_numeric(_r.col(data, x))
    if group is None:
        g = [x] * len(v)
        levels = [x]
    else:
        gs = _r.col(data, group)
        levels = ck_levels(gs)
        g = _r.as_character(gs)
    g = np.array(g, dtype=object)
    keep = np.isfinite(v) & np.array([e is not None for e in g], dtype=bool)
    if keep.sum() < 2:
        raise ValueError("Column '" + x + "' needs at least two finite values")
    rng = (float(v[keep].min()), float(v[keep].max()))

    def values_of(lv):
        return v[keep & (g == lv)]

    bws = []
    for lv in levels:
        xx = values_of(lv)
        if len(xx) < 2:
            bws.append(np.nan)
        else:
            bws.append(bandwidth * adjust if _r.is_number(bandwidth) else _stats.bw_nrd0(xx) * adjust)
    ext = 3 * np.nanmax(bws) if not all(np.isnan(bws)) else -math.inf
    if not math.isfinite(ext):
        ext = (rng[1] - rng[0]) * 0.1
    lo_, hi_ = rng[0] - ext, rng[1] + ext
    if position == "fill":
        lo_, hi_ = rng
    n_obs = int(keep.sum())
    curves = []
    for lv in levels:
        xx = values_of(lv)
        if len(xx) < 2:
            continue
        _, dy, bw = _stats.density(xx, bw=bandwidth, adjust=adjust, from_=lo_, to=hi_, n=256)
        curves.append({
            "name": lv, "n": len(xx), "bw": bw,
            "y": [float(e) for e in dy], "mean": _stats.mean(xx), "median": _stats.median(xx),
            "weight": len(xx) / n_obs,
        })
    if not curves:
        raise ValueError("Every group needs at least two values")
    if rug is None:
        rug = n_obs <= 1000
    ck_flag(rug, "rug")
    rug_data = None
    names = [c["name"] for c in curves]
    if rug:
        which = np.where(keep)[0]
        idx = np.random.default_rng().choice(which, 4000, replace=False) if n_obs > 4000 else which
        pos = {nm: i for i, nm in enumerate(names)}
        rug_data = {"v": [float(v[i]) for i in idx], "g": [pos.get(g[i]) for i in idx]}

    return Widget(
        data=None,
        scripts=chart_script("densityplot.js"),
        width=width,
        height=height,
        name="density_plot",
        options={
            "curves": curves,
            "from": lo_,
            "to": hi_,
            "rug": rug_data,
            "hasGroup": group is not None,
            "colors": ck_colors(colors, names),
            "position": position,
            "stat": stat,
            "fillOpacity": fill_opacity,
            "lineWidth": line_width,
            "valueFormat": value_format,
            "xtitle": x if x_title is None else x_title,
            "ytitle": ("Share" if position == "fill" else "Density") if y_title is None else y_title,
            "axisTitleFontSize": axis_title_font_size,
            "xFontSize": x_font_size,
            "yFontSize": y_font_size,
            "legend": legend,
            "legendFontSize": legend_font_size,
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
