from __future__ import annotations

import numpy as np
import pandas as pd

from .. import _r
from .._utils import ddplot_script, match_arg
from .._widget import Widget


def streamgraph(
    data,
    x,
    group,
    value,
    offset=("wiggle", "silhouette", "expand"),
    order=("insideOut", "none", "reverse", "ascending", "descending"),
    curve=("basis", "catmullRom", "monotoneX", "linear", "step"),
    colors=None,
    color_palette="Tableau10",
    opacity=0.9,
    stroke_col="white",
    stroke_width=0.5,
    labels=True,
    label_font_size=11,
    label_col=None,
    tooltip=True,
    hover=True,
    animate=True,
    legend=True,
    legend_font_size=11,
    value_format=",.2~f",
    x_format=None,
    x_ticks=None,
    x_font_size=11,
    grid_col="#e6e6e6",
    x_title=None,
    x_title_font_size=13,
    title=None,
    title_font_size=16,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    axis_col="black",
    width=None,
    height=None,
) -> Widget:
    """Create a streamgraph.

    A streamgraph is a stacked area chart whose baseline is not fixed at zero
    but displaced around a central axis, so the layers flow like a river. It
    shows how the composition of a total changes over time while keeping
    attention on the shape of each layer rather than on exact values. The form
    was popularised by Lee Byron and Martin Wattenberg's "Stacked Graphs:
    Geometry & Aesthetics" (2008); this implementation reproduces the look and
    feel of the Highcharts streamgraph in plain D3.

    Unlike ``stacked_area_chart()``, which takes wide data and stacks areas on
    a zero baseline, ``streamgraph()`` takes long (tidy) data, uses a centred
    baseline (``offset``), orders layers inside out so the largest layers sit
    in the middle, and labels each layer inline at its thickest point instead
    of relying on a separate legend.

    The chart is interactive: hovering a layer highlights it while the others
    dim, a vertical crosshair snaps to the nearest x value and shows a tooltip
    with the value of every layer at that x, and (when ``legend = True``)
    hovering a legend item focuses its layer while clicking it hides or shows
    the layer, re-stacking the stream with an animation. Missing
    ``x``/``group`` combinations are treated as zero.

    Parameters
    ----------
    data
        The data frame containing the variables to consider, in long format
        (one row per x value and group).
    x
        The name of the column holding the x values. Must be numeric (e.g.
        years), date or date-time.
    group
        The name of the column holding the layer (series) names. If it is a
        categorical column, the order of its categories is used as the layer
        order when ``order = "none"`` and in the legend.
    value
        The name of the numeric, non-negative column holding the thickness of
        each layer. Rows sharing the same ``x`` and ``group`` are summed.
        ``None`` values are treated as zero.
    offset
        The baseline of the stream. ``"wiggle"`` (default) minimises the
        weighted change in slope of the layers (the classic streamgraph),
        ``"silhouette"`` centres the stream symmetrically around zero, and
        ``"expand"`` normalises every x to 100% (a percent axis is then shown
        on the left).
    order
        The order in which layers are stacked. ``"insideOut"`` (default) puts
        the layers that peak earliest in the middle and the later ones on the
        outside, which works best with ``"wiggle"``. ``"none"`` keeps the order
        of the ``group`` column (categories or first appearance), ``"reverse"``
        reverses it, and ``"ascending"`` / ``"descending"`` sort the layers by
        their total.
    curve
        The curve used to interpolate the layers: ``"basis"`` (default, smooth
        B-spline that never lets layers cross), ``"catmullRom"``,
        ``"monotoneX"``, ``"linear"`` or ``"step"``.
    colors
        Optional. A list of colors, one per layer (recycled if shorter).
        Defaults to ``None``, which uses ``color_palette``.
    color_palette
        D3 categorical color scheme used when ``colors`` is ``None`` (e.g.
        ``"Tableau10"``, ``"Category10"``, ``"Set2"``, ``"Paired"``). Defaults
        to ``"Tableau10"``.
    opacity
        Fill opacity of the layers (0 to 1). Defaults to ``0.9``.
    stroke_col
        Color of the thin line separating the layers. Defaults to ``"white"``.
    stroke_width
        Width of the separating line in pixels. Defaults to ``0.5``.
    labels
        Whether to write each layer's name inside the layer, at its thickest
        point. Labels that do not fit their layer are hidden. Defaults to
        ``True``.
    label_font_size
        Font size of the inline layer labels. Defaults to ``11``.
    label_col
        Optional. Color of the inline labels. Defaults to ``None``, which picks
        white or near-black automatically for contrast with each layer's fill.
    tooltip
        Whether to show the vertical crosshair and the tooltip listing every
        layer's value at the hovered x. Defaults to ``True``.
    hover
        Whether hovering a layer (or a legend item) highlights it and dims the
        others. Defaults to ``True``.
    animate
        Whether the stream is revealed from left to right on first render.
        Defaults to ``True``.
    legend
        Whether to show an interactive legend under the chart (hover to focus a
        layer, click to hide or show it). Defaults to ``True``.
    legend_font_size
        Font size of the legend text. Defaults to ``11``.
    value_format
        A d3-format specifier used to display the values in the tooltip (e.g.
        ``",.0f"``, ``"$,.2s"``, ``".1f"``). Defaults to ``",.2~f"``.
    x_format
        Optional. Format of the x values on the axis and in the tooltip header:
        a d3-format specifier for numeric ``x`` (e.g. ``"d"``) or a
        d3-time-format specifier for dates (e.g. ``"%b %Y"``). Defaults to
        ``None``, which picks a sensible format automatically.
    x_ticks
        Optional. Approximate number of x-axis ticks. Defaults to ``None``
        (chosen from the chart width).
    x_font_size
        Font size of the x-axis tick labels. Defaults to ``11``.
    grid_col
        Color of the vertical grid lines drawn at each x tick. Use ``None`` or
        ``"transparent"`` to hide them. Defaults to ``"#e6e6e6"``.
    x_title
        Optional. Title of the x-axis.
    x_title_font_size
        Font size of the x-axis title. Defaults to ``13``.
    title
        Optional. Title of the chart.
    title_font_size
        Font size of the chart title. Defaults to ``16``.
    font
        The font family used for all text. Defaults to ``"Verdana, Geneva,
        Tahoma, sans-serif"``.
    bg_col
        Background color of the SVG. Defaults to ``"white"``.
    axis_col
        Color of the x-axis, the titles, the crosshair and the legend text.
        Defaults to ``"black"``.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        An SVG streamgraph.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame.")
    for arg, nm in (("x", x), ("group", group), ("value", value)):
        if not isinstance(nm, str):
            raise ValueError("'" + arg + "' must be a single column name.")
        if not _r.has_col(df, nm):
            raise ValueError("Column '" + nm + "' not found in data.")
    xv, vv, gv = _r.col(df, x), _r.col(df, value), _r.col(df, group)
    is_date = _r.is_date(xv) or _r.is_datetime(xv)
    if not _r.is_numeric(xv) and not is_date:
        raise ValueError("Column '" + x + "' must be numeric, Date or POSIXct.")
    if not _r.is_numeric(vv):
        raise ValueError("Column '" + value + "' must be numeric.")
    vals = _r.as_numeric(vv)
    if np.any(vals[~np.isnan(vals)] < 0):
        raise ValueError("Column '" + value + "' must not contain negative values.")
    offset = match_arg(offset, ["wiggle", "silhouette", "expand"], "offset")
    order = match_arg(order, ["insideOut", "none", "reverse", "ascending", "descending"], "order")
    curve = match_arg(curve, ["basis", "catmullRom", "monotoneX", "linear", "step"], "curve")
    if not _r.is_number(opacity) or opacity < 0 or opacity > 1:
        raise ValueError("'opacity' must be a single number between 0 and 1.")
    if colors is not None and not _r.is_character_vec(colors):
        raise ValueError("'colors' must be NULL or a character vector of colors.")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    # x as milliseconds since epoch for dates (rendered with a UTC time scale)
    x_num = _r.time_ms(xv) if is_date else _r.as_numeric(xv)
    keep = ~np.isnan(x_num) & ~_r.na_mask(gv)
    if not keep.any():
        raise ValueError("No complete rows: '" + x + "' and '" + group + "' are all NA.")
    gs = _r.as_character(gv)
    if _r.is_factor(gv):
        groups = _r.factor_levels(_r.sub(gv, keep))
    else:
        groups = _r.unique(g for g, k in zip(gs, keep) if k)
    vals = np.where(np.isnan(vals), 0, vals)
    long = pd.DataFrame({
        "x": x_num[keep],
        "group": [g for g, k in zip(gs, keep) if k],
        "value": vals[keep],
    })
    # Sum duplicated x/group rows
    if long.duplicated(["x", "group"]).any():
        long = pd.DataFrame(_r.aggregate({"value": list(long["value"])},
                                         {"x": list(long["x"]), "group": list(long["group"])}, _r.fsum))
    if long["x"].nunique() < 2:
        raise ValueError("Column '" + x + "' must contain at least two distinct values.")
    return Widget(
        data=long,
        scripts=ddplot_script("streamgraph.js"),
        width=width,
        height=height,
        name="streamgraph",
        options={
            "groups": groups,
            "xType": "date" if is_date else "number",
            "offset": offset,
            "order": order,
            "curve": curve,
            "colors": [] if colors is None else (colors if isinstance(colors, dict) else list(_r.as_vec(colors))),
            "colorPalette": color_palette,
            "opacity": opacity,
            "strokeCol": stroke_col,
            "strokeWidth": stroke_width,
            "labels": labels,
            "labelFontSize": label_font_size,
            "labelCol": label_col,
            "tooltip": tooltip,
            "hover": hover,
            "animate": animate,
            "legend": legend,
            "legendFontSize": legend_font_size,
            "valueFormat": value_format,
            "xFormat": x_format,
            "xticks": x_ticks,
            "xFontSize": x_font_size,
            "gridCol": "transparent" if grid_col is None or _r.is_na(grid_col) else grid_col,
            "xtitle": x_title,
            "xtitleFontSize": x_title_font_size,
            "title": title,
            "titleFontSize": title_font_size,
            "font": font,
            "bgcol": bg_col,
            "axisCol": axis_col,
        },
    )
