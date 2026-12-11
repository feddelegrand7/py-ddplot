from __future__ import annotations

import math
import warnings

import numpy as np
import pandas as pd

from .. import _r, _stats
from .._utils import ddplot_script, match_arg
from .._widget import Widget

_PALETTE = ["#4269d0", "#efb118", "#ff725c", "#6cc5b0", "#3ca951",
            "#ff8ab7", "#a463f2", "#97bbf5", "#9c6b4e", "#9498a0"]


def scatter_plot(
    data,
    x,
    y,
    col=None,
    size=4,
    x_ticks=None,
    y_ticks=None,
    x_title=None,
    x_title_font_size=13,
    y_title=None,
    y_title_font_size=13,
    title=None,
    title_font_size=20,
    stroke=None,
    stroke_width=None,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    opacity=0.8,
    axis_col="#333333",
    width=None,
    height=None,
    group=None,
    size_by=None,
    size_range=(3, 16),
    label=None,
    show_labels=None,
    tooltip=True,
    trend=("none", "lm", "loess"),
    ci=True,
    span=0.75,
    x_scale=("linear", "log"),
    y_scale=("linear", "log"),
    h_lines=None,
    v_lines=None,
    legend=None,
    brush=True,
    animate=True,
    x_format=None,
    y_format=None,
    subtitle=None,
    subtitle_font_size=13,
    grid_col="#e9e9e9",
) -> Widget:
    """Create an interactive scatter plot.

    Plots two numeric variables against each other. Points can be coloured by a
    group (categorical or continuous), sized by a third variable (bubble
    chart), labelled, and summarised with a linear or LOESS trend line and its
    confidence band. The chart is interactive: hovering a point shows its
    values, the legend hides or isolates groups, and dragging a box selects
    points, which can then be zoomed into.

    Parameters
    ----------
    data
        The data frame containing the variables.
    x
        The name of the numeric x-variable.
    y
        The name of the numeric y-variable.
    col
        Colour of the points. A single colour when there is no ``group``. With
        a categorical ``group``, a list of colours (recycled; a dict maps
        colours to groups). With a numeric ``group``, two colours or more
        define the gradient. Defaults to a built-in palette (viridis for a
        numeric ``group``).
    size
        The radius of the points in pixels when ``size_by`` is not used.
        Defaults to 4.
    x_ticks
        Optional. The approximate number of x-axis ticks.
    y_ticks
        Optional. The approximate number of y-axis ticks.
    x_title
        Optional. The title of the x-axis. Defaults to the name of ``x``; use
        ``""`` to hide it.
    x_title_font_size
        The font size of the x-axis title. Defaults to 13.
    y_title
        Optional. The title of the y-axis, drawn above the axis. Defaults to
        the name of ``y``; use ``""`` to hide it.
    y_title_font_size
        The font size of the y-axis title. Defaults to 13.
    title
        Optional. The title of the plot.
    title_font_size
        The font size of the plot title. Defaults to 20.
    stroke
        Optional. The stroke colour of the points. Defaults to the background
        colour, which separates overlapping points.
    stroke_width
        Optional. The stroke width of the points.
    font
        The font family to consider for the titles. Defaults to "Verdana,
        Geneva, Tahoma, sans-serif".
    bg_col
        The background color of the SVG. Defaults to "white".
    opacity
        The opacity of the points (from 0 to 1). Defaults to 0.8.
    axis_col
        The colour of the axes, labels and titles. Defaults to "#333333".
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.
    group
        Optional. The name of a column used to colour the points. A string,
        categorical or boolean column gives one colour per group and a
        clickable legend; a numeric column gives a colour gradient. Convert a
        numeric column with ``.astype("category")`` to treat it as categories.
    size_by
        Optional. The name of a numeric column mapped to the point area (bubble
        chart).
    size_range
        The minimum and maximum radius in pixels used with ``size_by``.
        Defaults to ``[3, 16]``.
    label
        Optional. The name of a column identifying each point. It is used as
        the tooltip title and by ``show_labels``.
    show_labels
        Optional. Draws text labels next to points: ``True`` labels every
        point, a list of strings labels the points whose ``label`` matches.
        Requires ``label``.
    tooltip
        ``True`` (default) shows a tooltip on hover, ``False`` disables it. A
        list of column names adds those columns to the tooltip.
    trend
        Adds a trend line: ``"none"`` (default), ``"lm"`` (linear regression)
        or ``"loess"``. With a categorical ``group``, one line is fitted per
        group. With a log scale, the fit is computed on the log values.
    ci
        Boolean. Draw the 95% confidence band around the trend line. Defaults
        to ``True``.
    span
        The LOESS smoothing parameter. Defaults to 0.75.
    x_scale
        The x-axis scale: ``"linear"`` (default) or ``"log"``. Rows with
        non-positive values are dropped with a log scale.
    y_scale
        The y-axis scale: ``"linear"`` (default) or ``"log"``.
    h_lines
        Optional. Numeric values drawn as horizontal dashed reference lines;
        names are used as labels.
    v_lines
        Optional. Numeric values drawn as vertical dashed reference lines;
        names are used as labels.
    legend
        Boolean. Show the legend. When ``None`` (default), it is shown when
        ``group`` or ``size_by`` is used.
    brush
        Boolean. Enable drag-to-select and zoom. Defaults to ``True``.
    animate
        Boolean. Animate the points when the chart is first drawn. Defaults to
        ``True``.
    x_format
        Optional. d3-format strings for the axes and the tooltip, e.g.
        ``",.0f"``, ``".1%"`` or ``"$,.2f"``.
    y_format
        Optional. d3-format strings for the axes and the tooltip, e.g.
        ``",.0f"``, ``".1%"`` or ``"$,.2f"``.
    subtitle
        Optional. A subtitle drawn under the title.
    subtitle_font_size
        The font size of the subtitle. Defaults to 13.
    grid_col
        The colour of the grid lines. Defaults to "#e9e9e9"; use ``None`` to
        hide them.

    Returns
    -------
    ddplot.Widget
        An interactive SVG scatter plot (an r2d3 htmlwidget).
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.

    Notes
    -----
    **Interactions.** - Hover a point to see its values; hover a trend line to
    see the fit (slope, intercept and R-squared for ``trend = "lm"``).

    - Click a legend entry to hide or show a group, double-click it to isolate
      it. Hovering a legend entry highlights the group.
    - Drag on the chart to select points (when ``brush = True``). The toolbar
      then offers *Zoom* and *Clear*. Double-click the chart to reset the zoom.
    """
    trend = match_arg(trend, ["none", "lm", "loess"], "trend")
    x_scale = match_arg(x_scale, ["linear", "log"], "x_scale")
    y_scale = match_arg(y_scale, ["linear", "log"], "y_scale")
    data = _r.as_df(data)
    if data is None:
        raise ValueError("'data' must be a data frame")
    data = data.reset_index(drop=True)
    if not isinstance(x, str) or not isinstance(y, str) or not _r.has_col(data, x) or not _r.has_col(data, y):
        raise ValueError("Please check that x and y belong to the specified data frame")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")

    def check_column(nm, what):
        if nm is not None and (not isinstance(nm, str) or not _r.has_col(data, nm)):
            raise ValueError("'" + what + "' must be the name of a column of 'data'")

    check_column(group, "group")
    check_column(size_by, "size_by")
    check_column(label, "label")
    xcol, ycol = _r.col(data, x), _r.col(data, y)
    if not _r.is_numeric(xcol) or not _r.is_numeric(ycol):
        raise ValueError("'x' and 'y' must be numeric columns")
    if not _r.is_number(size) or size <= 0:
        raise ValueError("'size' must be a positive number")
    sr = _r.as_vec(size_range)
    if len(sr) != 2 or not all(_r.is_number(v) for v in sr) or any(v <= 0 for v in sr):
        raise ValueError("'size_range' must be two positive numbers")
    if not _r.is_number(opacity) or opacity < 0 or opacity > 1:
        raise ValueError("'opacity' must be a number between 0 and 1")
    if show_labels is not None and label is None:
        raise ValueError("'show_labels' requires 'label'")

    n = len(data)
    xv, yv = _r.as_numeric(xcol), _r.as_numeric(ycol)
    keep = np.isfinite(xv) & np.isfinite(yv)
    with np.errstate(invalid="ignore"):
        if x_scale == "log" and np.any(keep & (xv <= 0)):
            warnings.warn("Rows with x <= 0 are dropped with x_scale = \"log\"")
            keep = keep & (xv > 0)
        if y_scale == "log" and np.any(keep & (yv <= 0)):
            warnings.warn("Rows with y <= 0 are dropped with y_scale = \"log\"")
            keep = keep & (yv > 0)
    pts = {"x": list(xv), "y": list(yv), "i": list(range(1, n + 1))}

    # ---- colour ----
    group_type = "none"
    levels = None
    colors = None
    named_col = isinstance(col, dict)
    cols = _r.as_vec(col)
    if group is not None:
        gs = _r.col(data, group)
        if _r.is_numeric(gs):
            group_type = "continuous"
            gv = _r.as_numeric(gs)
            pts["g"] = [v if math.isfinite(v) else None for v in gv]
            if col is not None:
                if len(cols) < 2:
                    raise ValueError("with a numeric 'group', 'col' must have two colours or more")
                colors = [str(c) for c in cols]
        else:
            group_type = "categorical"
            gv = _r.as_character(gs)
            if _r.is_factor(gs):
                levels = _r.factor_levels(_r.sub(gs, keep))
            else:
                levels = _r.sort_str(_r.unique(g for g, k in zip(gv, keep) if k and g is not None))
            if any(g is None for g, k in zip(gv, keep) if k):
                gv = ["(missing)" if g is None else g for g in gv]
                levels = levels + ["(missing)"]
            pts["g"] = gv
            colors = _r.rep_len(_PALETTE, len(levels))
            if col is not None:
                if named_col:
                    m = {str(k): v for k, v in col.items()}
                    colors = [m[lv] if m.get(lv) is not None else c for lv, c in zip(levels, colors)]
                else:
                    colors = [str(c) for c in _r.rep_len(cols, len(levels))]
    point_col = _PALETTE[0] if (col is None or group_type != "none") else str(cols[0])

    # ---- size, label, tooltip ----
    if size_by is not None:
        sc = _r.col(data, size_by)
        if not _r.is_numeric(sc):
            raise ValueError("'size_by' must be a numeric column")
        pts["s"] = [v if math.isfinite(v) else None for v in _r.as_numeric(sc)]
    if label is not None:
        pts["l"] = _r.as_character(_r.col(data, label))
        if _r.is_true(show_labels):
            pts["a"] = [True] * n
        elif isinstance(show_labels, str) or (isinstance(show_labels, (list, tuple)) and
                                              all(isinstance(e, str) for e in show_labels)):
            wanted = set(_r.as_vec(show_labels))
            pts["a"] = [lab in wanted for lab in pts["l"]]
        elif show_labels is not None and not _r.is_false(show_labels):
            raise ValueError("'show_labels' must be TRUE, FALSE or a character vector of labels")
    tooltip_on = not _r.is_false(tooltip)
    tip_names = None
    if isinstance(tooltip, str) or (isinstance(tooltip, (list, tuple)) and all(isinstance(e, str) for e in tooltip)):
        tips = _r.as_vec(tooltip)
        missing = [t for t in tips if t not in list(data.columns)]
        if missing:
            raise ValueError("'tooltip' columns not found in 'data': " + ", ".join(missing))
        tip_names = tips
        for k, t in enumerate(tips):
            v = _r.col(data, t)
            if _r.is_numeric(v):
                pts["t%d" % k] = [e if math.isfinite(e) else None for e in _r.as_numeric(v)]
            else:
                pts["t%d" % k] = ["" if e is None else e for e in _r.as_character(v)]
    elif not _r.is_bool(tooltip):
        raise ValueError("'tooltip' must be TRUE, FALSE or a character vector of column names")
    pts = pd.DataFrame(pts)[keep].reset_index(drop=True)

    # ---- trend lines ----
    trends = None
    if trend != "none" and len(pts) > 0:
        if group_type == "categorical":
            trends = []
            for lv in levels:
                sub = pts[pts["g"] == lv]
                trends.append(fit_scatter_trend(sub["x"].to_numpy(), sub["y"].to_numpy(), trend, ci, span,
                                                x_scale == "log", y_scale == "log", lv))
        else:
            trends = [fit_scatter_trend(pts["x"].to_numpy(), pts["y"].to_numpy(), trend, ci, span,
                                        x_scale == "log", y_scale == "log", None)]
        trends = [t for t in trends if t is not None]
        if not trends:
            trends = None

    def ref_lines(v, what):
        if v is None:
            return None
        if not _r.is_numeric_vec(v):
            raise ValueError("'" + what + "' must be a numeric vector")
        if isinstance(v, dict):
            return [{"value": val, "label": str(k)} for k, val in v.items()]
        return [{"value": val, "label": ""} for val in _r.as_vec(v)]

    if legend is None:
        legend = group_type != "none" or size_by is not None

    return Widget(
        data=pts,
        scripts=ddplot_script("scatterplot.js"),
        name="scatter_plot",
        options={
            "x": x,
            "y": y,
            "col": point_col,
            "size": size,
            "groupType": group_type,
            "group": group,
            "levels": [] if levels is None else levels,
            "colors": [] if colors is None else colors,
            "sizeBy": size_by,
            "sizeRange": sr,
            "label": label,
            "tooltip": tooltip_on,
            "tipNames": [] if tip_names is None else tip_names,
            "trend": trend,
            "trends": trends,
            "span": span,
            "xScale": x_scale,
            "yScale": y_scale,
            "hlines": ref_lines(h_lines, "h_lines"),
            "vlines": ref_lines(v_lines, "v_lines"),
            "legend": _r.is_true(legend),
            "brush": _r.is_true(brush),
            "animate": _r.is_true(animate),
            "xFormat": x_format,
            "yFormat": y_format,
            "xticks": x_ticks,
            "yticks": y_ticks,
            "xtitle": x if x_title is None else x_title,
            "ytitle": y if y_title is None else y_title,
            "title": title,
            "subtitle": subtitle,
            "font": font,
            "stroke": stroke,
            "strokeWidth": stroke_width,
            "width": width,
            "height": height,
            "xtitleFontSize": x_title_font_size,
            "ytitleFontSize": y_title_font_size,
            "titleFontSize": title_font_size,
            "subtitleFontSize": subtitle_font_size,
            "bgcol": bg_col,
            "gridCol": None if grid_col is None or _r.is_na(grid_col) else grid_col,
            "opacity": opacity,
            "axisCol": axis_col,
        },
    )


def fit_scatter_trend(xx, yy, method, ci, span, x_log, y_log, group):
    """Fit a trend line for scatter_plot(): on log10 values when an axis uses a
    log scale; the line (and 95% band) on an 80-point grid, back-transformed."""
    tx = np.log10(xx) if x_log else np.asarray(xx, dtype=float)
    ty = np.log10(yy) if y_log else np.asarray(yy, dtype=float)
    if len(set(tx.tolist())) < 3:
        return None
    grid = np.linspace(tx.min(), tx.max(), 80)
    stats_out = {"n": len(tx)}
    if method == "lm":
        fit, lo, hi, slope, intercept, r2 = _stats.lm_band(tx, ty, grid)
        stats_out["slope"] = slope
        stats_out["intercept"] = intercept
        stats_out["r2"] = r2
    else:
        try:
            fit, se, df = _stats.loess_band(tx, ty, grid, span)
        except (ValueError, np.linalg.LinAlgError, ZeroDivisionError):
            return None
        tq = _stats.qt(0.975, df) if math.isfinite(df) and df > 0 else 1.96
        lo = fit - tq * se
        hi = fit + tq * se
        stats_out["span"] = span
    ok = np.isfinite(fit)
    if ok.sum() < 2:
        return None

    def back_x(v):
        return 10 ** v if x_log else v

    def back_y(v):
        return 10 ** v if y_log else v

    band_ok = _r.is_true(ci) and bool(np.all(np.isfinite(lo[ok]))) and bool(np.all(np.isfinite(hi[ok])))
    return {
        "group": group,
        "method": method,
        "x": list(back_x(grid[ok])),
        "y": list(back_y(fit[ok])),
        "lo": list(back_y(lo[ok])) if band_ok else None,
        "hi": list(back_y(hi[ok])) if band_ok else None,
        "stats": stats_out,
    }
