from __future__ import annotations

import numpy as np
import pandas as pd

from .. import _r
from .._utils import ddplot_script, match_arg
from .._widget import Widget


def hexbin_plot(
    data,
    x,
    y,
    bin_width=12,
    size_by_count=False,
    color_palette="YlGnBu",
    reverse_colors=False,
    color_scale=("linear", "sqrt", "log"),
    legend=True,
    legend_title="Count",
    tooltip=True,
    hover=True,
    animate=True,
    opacity=1,
    stroke="white",
    stroke_width=0.5,
    grid=True,
    grid_col="#e5e5e5",
    x_title=None,
    y_title=None,
    x_title_font_size=13,
    y_title_font_size=13,
    title=None,
    title_font_size=16,
    x_font_size=11,
    y_font_size=11,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    axis_col="black",
    width=None,
    height=None,
) -> Widget:
    """Create a hexbin plot.

    A hexbin plot is a two-dimensional histogram: the x/y plane is tiled with a
    grid of regular hexagons, every observation is assigned to the hexagon it
    falls into, and each hexagon is colored by the number of observations it
    contains. It is a readable alternative to a scatter plot when there are too
    many points to see individually (overplotting), because dense regions
    remain distinguishable instead of turning into a solid blob.

    The look is inspired by the ``hexbin`` transform of the Observable Plot
    library: light gridlines, a sequential color scale with a continuous
    legend, and an optional mode where the hexagon *size* (area) also encodes
    the count. Binning is done in pixel space, so the hexagons are always
    regular regardless of the units of ``x`` and ``y``.

    The plot is interactive: hovering a hexagon outlines it, marks its count on
    the color legend and (when ``tooltip = True``) shows a tooltip with the bin
    count, its share of all observations, and the x/y range covered by the
    hexagon.

    Parameters
    ----------
    data
        The data frame containing the variables to consider.
    x
        The name of the numeric column mapped to the horizontal axis.
    y
        The name of the numeric column mapped to the vertical axis.
    bin_width
        The radius of each hexagon in pixels (distance from its center to a
        corner). Larger values give fewer, coarser bins. Defaults to ``12``.
    size_by_count
        Boolean. When ``True``, the area of each hexagon is also proportional
        to its count (the largest bin fills its cell), in addition to the fill
        color. Defaults to ``False``.
    color_palette
        The name of a D3 sequential color interpolator, without the
        ``"interpolate"`` prefix (e.g. ``"Viridis"``, ``"Blues"``,
        ``"YlGnBu"``, ``"Magma"``, ``"Turbo"``). Defaults to ``"YlGnBu"``.
    reverse_colors
        Boolean. Whether to reverse the direction of the color palette.
        Defaults to ``False``.
    color_scale
        How counts are mapped to colors: ``"linear"`` (default), ``"sqrt"`` or
        ``"log"``. Use ``"sqrt"`` or ``"log"`` when a few very dense bins wash
        out the rest.
    legend
        Boolean. Whether to draw the continuous color legend. Defaults to
        ``True``.
    legend_title
        Title of the color legend. Defaults to ``"Count"``.
    tooltip
        Boolean. Whether to show a tooltip when a hexagon is hovered. Defaults
        to ``True``.
    hover
        Boolean. When ``True`` (default), hovering a hexagon outlines it and
        marks its count on the legend.
    animate
        Boolean. When ``True`` (default), hexagons grow into place with a short
        staggered entry animation on first render.
    opacity
        Fill opacity of the hexagons (0 to 1). Defaults to ``1``.
    stroke
        Stroke color of the hexagons. Defaults to ``"white"``.
    stroke_width
        Stroke width of the hexagons in pixels. Defaults to ``0.5``.
    grid
        Boolean. Whether to draw light gridlines behind the hexagons. Defaults
        to ``True``.
    grid_col
        Color of the gridlines. Defaults to ``"#e5e5e5"``.
    x_title
        Optional. Title of the x-axis. Defaults to the value of ``x``.
    y_title
        Optional. Title of the y-axis. Defaults to the value of ``y``.
    x_title_font_size
        Font size of the x-axis title. Defaults to ``13``.
    y_title_font_size
        Font size of the y-axis title. Defaults to ``13``.
    title
        Optional. Title of the chart.
    title_font_size
        Font size of the chart title. Defaults to ``16``.
    x_font_size
        Font size of the x-axis tick labels. Defaults to ``11``.
    y_font_size
        Font size of the y-axis tick labels. Defaults to ``11``.
    font
        The font family used for all text. Defaults to ``"Verdana, Geneva,
        Tahoma, sans-serif"``.
    bg_col
        Background color of the SVG. Defaults to ``"white"``.
    axis_col
        Color of axis lines, ticks, labels and titles. Defaults to ``"black"``.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        An SVG hexbin plot.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    data = _r.as_df(data)
    if data is None:
        raise ValueError("'data' must be a data frame.")
    if not isinstance(x, str):
        raise ValueError("'x' must be a single column name.")
    if not isinstance(y, str):
        raise ValueError("'y' must be a single column name.")
    for c in (x, y):
        if not _r.has_col(data, c):
            raise ValueError("Column '" + c + "' not found in data.")
    for c in (x, y):
        if not _r.is_numeric(_r.col(data, c)):
            raise ValueError("Column '" + c + "' must be numeric.")
    if not _r.is_finite(bin_width) or bin_width <= 0:
        raise ValueError("'bin_width' must be a single positive number (hexagon radius in pixels).")
    if not isinstance(color_palette, str):
        raise ValueError("'color_palette' must be a single D3 interpolator name, e.g. \"Viridis\" or \"Blues\".")
    if not _r.is_number(opacity) or opacity < 0 or opacity > 1:
        raise ValueError("'opacity' must be a single number between 0 and 1.")
    color_scale = match_arg(color_scale, ["linear", "sqrt", "log"], "color_scale")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    # Only the two plotted columns are sent to the browser; hexbin plots are
    # meant for large data, so shipping every column would bloat the widget.
    xv = _r.as_numeric(_r.col(data, x))
    yv = _r.as_numeric(_r.col(data, y))
    ok = np.isfinite(xv) & np.isfinite(yv)
    plot_data = pd.DataFrame({"x": xv[ok], "y": yv[ok]})
    if len(plot_data) == 0:
        raise ValueError("No rows with finite values in both '" + x + "' and '" + y + "'.")
    return Widget(
        data=plot_data,
        scripts=ddplot_script("hexbinplot.js"),
        width=width,
        height=height,
        name="hexbin_plot",
        options={
            "xName": x,
            "yName": y,
            "binWidth": bin_width,
            "sizeByCount": size_by_count,
            "colorPalette": color_palette,
            "reverseColors": reverse_colors,
            "colorScale": color_scale,
            "legend": legend,
            "legendTitle": legend_title,
            "tooltip": tooltip,
            "hover": hover,
            "animate": animate,
            "opacity": opacity,
            "stroke": stroke,
            "strokeWidth": stroke_width,
            "grid": grid,
            "gridCol": grid_col,
            "xtitle": x if x_title is None else x_title,
            "ytitle": y if y_title is None else y_title,
            "xtitleFontSize": x_title_font_size,
            "ytitleFontSize": y_title_font_size,
            "title": title,
            "titleFontSize": title_font_size,
            "xFontSize": x_font_size,
            "yFontSize": y_font_size,
            "font": font,
            "bgcol": bg_col,
            "axisCol": axis_col,
        },
    )
