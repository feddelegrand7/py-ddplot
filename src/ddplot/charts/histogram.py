from __future__ import annotations

import numpy as np
import pandas as pd

from .. import _r
from .._utils import ddplot_script, match_arg
from .._widget import Widget
from ._race import paste_key

_PALETTE = ["#4269d0", "#efb118", "#ff725c", "#6cc5b0", "#3ca951",
            "#ff8ab7", "#a463f2", "#97bbf5", "#9c6b4e", "#9498a0"]


def histogram(
    x,
    bins=30,
    fill=None,
    x_font_size=11,
    y_font_size=11,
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
    opacity=None,
    axis_col="#333333",
    width=None,
    height=None,
    data=None,
    group=None,
    bin_width=None,
    breaks=None,
    position=("stacked", "overlay"),
    stat=("count", "percent", "density"),
    density=False,
    stats=None,
    ref_lines=None,
    rug=False,
    summary=True,
    corner_radius=2,
    legend=None,
    controls=True,
    tooltip=True,
    animate=True,
    x_format=None,
    x_prefix="",
    x_suffix="",
    subtitle=None,
    subtitle_font_size=13,
    grid_col="#e9e9e9",
) -> Widget:
    """Create an interactive histogram.

    Shows the distribution of a numeric variable as bars counting the
    observations in bins of equal width. The bins are computed in the browser,
    so their number can be changed from the chart. With ``group``, the bars are
    split by group, stacked or overlaid. A density curve, mean and median
    lines, reference lines and a rug can be added, and a summary of the data
    (number of observations, mean, median, standard deviation) is shown above
    the bars.

    Parameters
    ----------
    x
        A list, array or Series of numbers, or, when ``data`` is given, the
        name of a numeric column of ``data``.
    bins
        The approximate number of bins. The bins are given round widths (1, 2,
        2.5 or 5 times a power of ten), so the actual number can differ
        slightly. Defaults to 30. Ignored when ``bin_width`` or ``breaks`` is
        given.
    fill
        The colour of the bars. A single colour, or, with ``group``, one colour
        per group (a dict maps colours to groups). Defaults to a built-in
        palette.
    x_font_size
        The font size of the x-axis labels. Defaults to 11.
    y_font_size
        The font size of the y-axis labels. Defaults to 11.
    x_ticks
        Optional. The approximate number of x-axis ticks.
    y_ticks
        Optional. The approximate number of y-axis ticks.
    x_title
        Optional. The title of the x-axis. Defaults to the name of the variable
        (when it can be found); use ``""`` to hide it.
    x_title_font_size
        The font size of the x-axis title. Defaults to 13.
    y_title
        Optional. The title of the y-axis, drawn above it. Defaults to "Count",
        "Percent" or "Density"; use ``""`` to hide it.
    y_title_font_size
        The font size of the y-axis title. Defaults to 13.
    title
        Optional. The title of the plot.
    title_font_size
        The font size of the plot title. Defaults to 20.
    stroke
        Optional. The stroke colour of the bars.
    stroke_width
        Optional. The stroke width of the bars.
    font
        The font family to consider for the titles. Defaults to "Verdana,
        Geneva, Tahoma, sans-serif".
    bg_col
        The background color of the SVG. Defaults to "white".
    opacity
        The opacity of the bars (from 0 to 1). Defaults to 1, or 0.5 for
        overlaid groups.
    axis_col
        The colour of the axes, labels and titles. Defaults to "#333333".
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.
    data
        Optional. A data frame; ``x`` and ``group`` are then column names.
    group
        Optional. A list, array or Series of the same length as ``x`` (or, with
        ``data``, the name of a column) splitting the observations into groups,
        with one colour per group and a clickable legend.
    bin_width
        Optional. The width of the bins, in the units of ``x``.
    breaks
        Optional. A list of bin edges, for bins of unequal width (the bars are
        then scaled by density so their areas stay comparable). Values outside
        the edges are left out. The number of bins cannot be changed from the
        chart.
    position
        How groups are drawn: ``"stacked"`` (default) or ``"overlay"``
        (semi-transparent bars drawn on top of each other). It can be changed
        from the chart when ``controls = True``.
    stat
        What the bar heights show: ``"count"`` (default), ``"percent"`` (share
        of the observations) or ``"density"`` (so that the areas of the bars
        add up to 1). Overlaid groups are each normalised by their own number
        of observations, so groups of different sizes can be compared.
    density
        Add a density curve: ``True`` or ``"kde"`` for a kernel density
        estimate (Gaussian kernel, bandwidth from Silverman's rule of thumb),
        ``"normal"`` for the normal distribution with the mean and standard
        deviation of the data. The curve is scaled to the bars. With overlaid
        groups, one curve is drawn per group. Defaults to ``False``.
    stats
        Optional. Summary lines to draw across the bars: any of ``"mean"`` and
        ``"median"`` (``True`` draws both). With overlaid groups, one line is
        drawn per group.
    ref_lines
        Optional. Numeric values drawn as dashed vertical lines (e.g. a
        threshold or a target); names are used as labels.
    rug
        Boolean. Draw a small tick under the bars for every observation (up to
        5,000 observations). Defaults to ``False``.
    summary
        Boolean. Show the number of observations, the mean, the median and the
        standard deviation above the bars (or those of the selected range).
        Defaults to ``True``.
    corner_radius
        The radius of the rounded top corners of the bars, in pixels. Defaults
        to 2; use 0 for square bars.
    legend
        Boolean. Show the legend (with ``group``). Defaults to ``True`` when
        there is a group.
    controls
        Boolean. Show the buttons that change the bins, the counts /
        percentages and the layout. Defaults to ``True``.
    tooltip
        Boolean. Show a tooltip when hovering the bins. Defaults to ``True``.
    animate
        Boolean. Grow the bars when the chart is first drawn. Defaults to
        ``True``.
    x_format
        Optional. A D3 format string for the values of ``x`` (axis, tooltip and
        summary), such as ``",.0f"`` or ``".1f"``.
    x_prefix
        Optional. Text added before and after the values of ``x``, such as
        ``"$"`` or ``" km"``.
    x_suffix
        Optional. Text added before and after the values of ``x``, such as
        ``"$"`` or ``" km"``.
    subtitle
        Optional. A subtitle drawn under the title.
    subtitle_font_size
        The font size of the subtitle. Defaults to 13.
    grid_col
        The colour of the horizontal grid lines. Defaults to "#e9e9e9"; use
        ``None`` to hide them.

    Returns
    -------
    ddplot.Widget
        An interactive SVG histogram (an r2d3 htmlwidget).
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.

    Notes
    -----
    **Interactions.** - Hover a bin to see its range, its count, its share of
    the total and the share of the observations below its upper edge; with
    ``group``, the tooltip lists every group.

    - The buttons at the top right change the number of bins (- / +), switch
      between counts and percentages and, with ``group``, between stacked and
      overlaid bars.
    - Drag across the bars to select a range: the summary then describes the
      selected observations. "Zoom" re-bins the data within the range;
      double-click or "Reset zoom" goes back to the full range.
    - Click a legend entry to hide or show a group, double-click it to isolate
      it.

    **Python.** When ``x`` is a pandas Series, its name is the default x-axis
    title.
    """
    # the name of the variable, used as the default x-axis title: R reads it
    # from the call (histogram(mtcars$mpg)); here, from a named pandas Series
    x_name = None
    if data is None and isinstance(x, pd.Series) and x.name is not None:
        x_name = str(x.name)
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    position = match_arg(position, ["stacked", "overlay"], "position")
    stat = match_arg(stat, ["count", "percent", "density"], "stat")

    # ---- values and groups ----
    if data is not None:
        df_in = _r.as_df(data)
        if df_in is None:
            raise ValueError("'data' must be a data frame")
        if not isinstance(x, str) or not _r.has_col(df_in, x):
            raise ValueError("with 'data', 'x' must be the name of a column of 'data'")
        x_name = x
        xv = _r.col(df_in, x)
        if group is not None:
            if not isinstance(group, str) or not _r.has_col(df_in, group):
                raise ValueError("'group' must be the name of a column of 'data'")
            group_name = group
            gv = _r.col(df_in, group)
        else:
            group_name = None
            gv = None
    else:
        xv = x
        gv = group
        group_name = None if group is None else "Group"
        if gv is not None and _r.rlen(gv) != _r.rlen(xv):
            raise ValueError("'group' must have the same length as 'x'")
    if isinstance(xv, pd.DataFrame):
        raise ValueError("'x' is a data frame: pass it as 'data' and give the column name in 'x'")
    xs = xv if isinstance(xv, pd.Series) else pd.Series(_r.as_vec(xv))
    if not _r.is_numeric(xs):
        raise ValueError("'x' must be numeric")
    xs = _r.as_numeric(xs)
    if gv is not None:
        gs = gv if isinstance(gv, pd.Series) else pd.Series(_r.as_vec(gv))
        if _r.is_factor(gs):
            lv = _r.factor_levels(gs)
            gs = _r.as_character(gs)
        else:
            gs = _r.as_character(gs)
            lv = _r.sort_str(_r.unique(g for g in gs if g is not None))
        if any(g is None for g in gs):
            gs = ["(missing)" if g is None else g for g in gs]
            lv = lv + ["(missing)"]
    keep = np.isfinite(xs)
    n_missing = int((~keep).sum())
    df = pd.DataFrame({"v": xs[keep]})
    if gv is not None:
        df["g"] = [g for g, k in zip(gs, keep) if k]
    if len(df) == 0:
        raise ValueError("'x' has no finite value to plot")
    groups = None if gv is None else [g for g in lv if g in set(df["g"])]

    # ---- arguments ----
    if not _r.is_finite(bins) or bins < 1:
        raise ValueError("'bins' must be a single number, 1 or more")
    if bin_width is not None and (not _r.is_number(bin_width) or not bin_width > 0):
        raise ValueError("'bin_width' must be a single positive number")
    if breaks is not None:
        bv = _r.as_vec(breaks)
        if not _r.is_numeric_vec(breaks) or len(bv) < 2 or not all(_r.is_finite(b) for b in bv):
            raise ValueError("'breaks' must be a numeric vector of at least two finite values")
        breaks = sorted(set(bv))
        if len(breaks) < 2:
            raise ValueError("'breaks' must contain at least two different values")
    if opacity is not None and (not _r.is_number(opacity) or opacity < 0 or opacity > 1):
        raise ValueError("'opacity' must be a number between 0 and 1")
    if _r.is_true(density):
        density = "kde"
    if _r.is_false(density) or density is None:
        density = "none"
    if not isinstance(density, str) or density not in ("none", "kde", "normal"):
        raise ValueError("'density' must be TRUE, FALSE, \"kde\" or \"normal\"")
    if _r.is_true(stats):
        stats = ["mean", "median"]
    if _r.is_false(stats):
        stats = None
    if stats is not None and (not _r.is_character_vec(stats) or not all(s in ("mean", "median") for s in _r.as_vec(stats))):
        raise ValueError("'stats' must be any of \"mean\" and \"median\"")
    if ref_lines is not None and not _r.is_numeric_vec(ref_lines):
        raise ValueError("'ref_lines' must be a numeric vector")
    ref_list = None
    if ref_lines is not None:
        if isinstance(ref_lines, dict):
            ref_list = [{"value": v, "label": str(k)} for k, v in ref_lines.items()]
        else:
            ref_list = [{"value": v, "label": ""} for v in _r.as_vec(ref_lines)]

    # ---- colours ----
    bar_fill = _PALETTE[0]
    group_colors = None
    if groups is not None:
        group_colors = _r.rep_len(_PALETTE, len(groups))
        if fill is not None:
            if isinstance(fill, dict):
                m = {str(k): v for k, v in fill.items()}
                group_colors = [m[g] if m.get(g) is not None else c for g, c in zip(groups, group_colors)]
            elif _r.rlen(fill) > 1:
                group_colors = _r.rep_len(fill, len(groups))
        group_colors = [_r.r_str(c) for c in group_colors]
    elif fill is not None:
        bar_fill = _r.r_str(list(fill.values())[0] if isinstance(fill, dict) else _r.as_vec(fill)[0])
    if x_title is None:
        x_title = x_name
    if legend is None:
        legend = groups is not None

    return Widget(
        data=df,
        scripts=ddplot_script("histogram.js"),
        name="histogram",
        options={
            "stateKey": paste_key("hist", x_name, group_name),
            "groups": [] if groups is None else groups,
            "groupName": group_name,
            "fill": bar_fill,
            "colors": [] if group_colors is None else group_colors,
            "bins": bins,
            "binWidth": bin_width,
            "breaks": breaks,
            "position": position,
            "stat": stat,
            "density": density,
            "stats": [] if stats is None else list(_r.as_vec(stats)),
            "refLines": ref_list,
            "rug": _r.is_true(rug),
            "summary": _r.is_true(summary),
            "nMissing": n_missing,
            "cornerRadius": corner_radius,
            "legend": _r.is_true(legend),
            "controls": _r.is_true(controls),
            "tooltip": _r.is_true(tooltip),
            "animate": _r.is_true(animate),
            "xFormat": x_format,
            "xPrefix": x_prefix,
            "xSuffix": x_suffix,
            "xticks": x_ticks,
            "yticks": y_ticks,
            "xtitle": x_title,
            "ytitle": y_title,
            "title": title,
            "subtitle": subtitle,
            "font": font,
            "stroke": stroke,
            "strokeWidth": stroke_width,
            "xFontSize": x_font_size,
            "yFontSize": y_font_size,
            "xtitleFontSize": x_title_font_size,
            "ytitleFontSize": y_title_font_size,
            "titleFontSize": title_font_size,
            "subtitleFontSize": subtitle_font_size,
            "bgcol": bg_col,
            "opacity": opacity,
            "axisCol": axis_col,
            "gridCol": None if grid_col is None or _r.is_na(grid_col) else grid_col,
            "width": width,
            "height": height,
        },
    )
