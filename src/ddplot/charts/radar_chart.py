from __future__ import annotations

import numpy as np
import pandas as pd

from .. import _r
from .._r import MISSING
from .._utils import ddplot_script, match_arg
from .._widget import Widget


def radar_chart(
    data,
    group=MISSING,
    axes=None,
    axis_labels=None,
    max_value=None,
    scale_each_axis=False,
    levels=5,
    grid_shape=("polygon", "circle"),
    colors=None,
    fill_opacity=0.2,
    line_width=2,
    point_radius=3,
    show_ticks=True,
    value_format=",",
    grid_col="#dddddd",
    hover=True,
    animate=True,
    legend=True,
    legend_font_size=12,
    label_font_size=12,
    tick_font_size=10,
    title=None,
    title_font_size=16,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    axis_col="black",
    width=None,
    height=None,
) -> Widget:
    """Create a radar chart.

    A radar chart (also called a spider or web chart) compares several
    quantitative variables at once by placing each one on its own spoke
    radiating from a common center. Each series (a row of the data) is drawn as
    a closed, translucent polygon joining its values on every spoke, so series
    can be compared by their overall shape and footprint. Concentric grid rings
    mark the scale. The look and feel is inspired by the radar chart of the
    `Chart.js <https://www.chartjs.org/>`_ JavaScript library, reimplemented
    here in plain D3.

    The chart is interactive: the polygons grow out from the center on first
    render, hovering a point shows a tooltip with its value while the other
    series fade, hovering a polygon focuses that series, and clicking a legend
    entry toggles the corresponding series on or off.

    Parameters
    ----------
    data
        The data frame containing the variables to consider, in wide format
        (one row per series).
    group
        The name of the column holding the series labels. Its values must be
        unique (one row per series).
    axes
        Optional. A list of at least three numeric column names, each drawn as
        a spoke of the radar. Defaults to ``None``, which uses every numeric
        column except ``group``.
    axis_labels
        Optional. A list of strings, the same length as ``axes``, of labels
        displayed at the end of each spoke. Defaults to the column names.
    max_value
        Optional. The value of the outer ring. With a shared scale, a single
        positive number; with ``scale_each_axis = True``, either a single
        number or one number per axis. Defaults to ``None``, which rounds the
        data maximum up to a "nice" value. Values above ``max_value`` are drawn
        on the outer ring.
    scale_each_axis
        Whether every axis gets its own scale running from 0 to that axis'
        (nice) maximum. Useful when the axes are measured in different units.
        The ring tick labels are then hidden and each axis label shows its
        maximum instead. Defaults to ``False`` (one scale shared by all axes).
    levels
        The number of concentric grid rings. Defaults to ``5``.
    grid_shape
        Shape of the grid rings, either ``"polygon"`` (default) or
        ``"circle"``.
    colors
        Optional. A list of colors, one per series (recycled if shorter).
        Defaults to ``None``, which uses a soft palette in the spirit of
        Chart.js.
    fill_opacity
        Opacity of the polygon fills, between 0 and 1. Defaults to ``0.2``.
    line_width
        Width of the polygon outlines in pixels. Defaults to ``2``.
    point_radius
        Radius of the point markers in pixels. Defaults to ``3``. Use ``0`` to
        hide the markers.
    show_ticks
        Whether to print the value of each grid ring along the top spoke
        (shared scale only). Defaults to ``True``.
    value_format
        A d3-format specifier used to display values in the ticks and the
        tooltip, e.g. ``".1f"`` or ``".0%"``. Defaults to ``","`` (thousands
        separator, insignificant zeros trimmed).
    grid_col
        Color of the grid rings and spokes. Defaults to ``"#dddddd"``.
    hover
        Whether to show a tooltip and highlight the hovered series. Defaults to
        ``True``.
    animate
        Whether the polygons grow out from the center on first render. Defaults
        to ``True``.
    legend
        Whether to display a clickable legend of the series. Defaults to
        ``True``.
    legend_font_size
        Font size of the legend text. Defaults to ``12``.
    label_font_size
        Font size of the axis labels. Defaults to ``12``.
    tick_font_size
        Font size of the grid ring tick labels. Defaults to ``10``.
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
        Color of the axis labels, tick labels, legend text and title. Defaults
        to ``"black"``.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        An SVG radar chart.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame.")
    if group is MISSING or not isinstance(group, str):
        raise ValueError("'group' must be a single column name.")
    if not _r.has_col(df, group):
        raise ValueError("Column '" + group + "' not found in data.")
    if axes is None:
        axes = [c for c in df.columns if _r.is_numeric(df[c]) and c != group]
    if not _r.is_character_vec(axes) and not (isinstance(axes, (list, tuple)) and len(axes) == 0):
        raise ValueError("'axes' must be a character vector of column names.")
    axes = list(_r.as_vec(axes))
    if len(axes) < 3:
        raise ValueError("A radar chart needs at least 3 numeric axes; got %d." % len(axes))
    if len(set(axes)) != len(axes):
        raise ValueError("'axes' must not contain duplicated names.")
    if group in axes:
        raise ValueError("'group' cannot also be one of the 'axes'.")
    missing_cols = [a for a in axes if a not in list(df.columns)]
    if missing_cols:
        raise ValueError("Column(s) not found in data: " + ", ".join(missing_cols))
    for a in axes:
        if not _r.is_numeric(df[a]):
            raise ValueError("Column '" + a + "' must be numeric.")
        v = _r.as_numeric(df[a])
        if np.isnan(v).any():
            raise ValueError("Column '" + a + "' contains missing values; "
                             "a radar polygon needs a value on every axis.")
        if np.any(v < 0):
            raise ValueError("Column '" + a + "' must contain non-negative values only.")
    if len(df) == 0:
        raise ValueError("'data' has no rows.")
    gs = _r.as_character(_r.col(df, group))
    if any(g is None for g in gs):
        raise ValueError("Column '" + group + "' contains missing values.")
    if len(set(gs)) != len(gs):
        raise ValueError("Column '" + group + "' must contain unique values (one row per series).")
    if axis_labels is None:
        axis_labels = axes
    if _r.rlen(axis_labels) != len(axes):
        raise ValueError("'axis_labels' must have the same length as 'axes' (%d)." % len(axes))
    axis_labels = [_r.r_str(v) for v in _r.as_vec(axis_labels)]
    if not _r.is_bool(scale_each_axis):
        raise ValueError("'scale_each_axis' must be TRUE or FALSE.")
    if max_value is not None:
        mv = _r.as_vec(max_value)
        if not _r.is_numeric_vec(max_value) or any(_r.is_na(v) for v in mv) or any(v <= 0 for v in mv):
            raise ValueError("'max_value' must be NULL or positive number(s).")
        if not scale_each_axis and len(mv) != 1:
            raise ValueError("'max_value' must be a single number when 'scale_each_axis = FALSE'.")
        if scale_each_axis and len(mv) not in (1, len(axes)):
            raise ValueError("'max_value' must be a single number or one number per axis (%d)." % len(axes))
        max_value = _r.rep_len(mv, len(axes)) if scale_each_axis else list(mv)
    if not _r.is_number(levels) or _r.is_na(levels) or levels < 1 or levels != round(levels):
        raise ValueError("'levels' must be a single positive whole number.")
    grid_shape = match_arg(grid_shape, ["polygon", "circle"], "grid_shape")
    if colors is not None and not _r.is_character_vec(colors):
        raise ValueError("'colors' must be NULL or a character vector of colors.")
    if not _r.is_number(fill_opacity) or fill_opacity < 0 or fill_opacity > 1:
        raise ValueError("'fill_opacity' must be a single number between 0 and 1.")
    if not _r.is_number(line_width) or line_width < 0:
        raise ValueError("'line_width' must be a single non-negative number.")
    if not _r.is_number(point_radius) or point_radius < 0:
        raise ValueError("'point_radius' must be a single non-negative number.")
    if not isinstance(value_format, str):
        raise ValueError("'value_format' must be a single d3-format string, e.g. ',.1f'.")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    plot_data = pd.concat([pd.DataFrame({group: gs}), df[axes].reset_index(drop=True)], axis=1)
    return Widget(
        data=plot_data,
        scripts=ddplot_script("radarchart.js"),
        width=width,
        height=height,
        name="radar_chart",
        options={
            "group": group,
            "axes": axes,
            "axisLabels": axis_labels,
            "maxValue": max_value,
            "scaleEachAxis": scale_each_axis,
            "levels": levels,
            "gridShape": grid_shape,
            "colors": [] if colors is None else (colors if isinstance(colors, dict) else list(_r.as_vec(colors))),
            "fillOpacity": fill_opacity,
            "lineWidth": line_width,
            "pointRadius": point_radius,
            "showTicks": show_ticks,
            "valueFormat": value_format,
            "gridCol": grid_col,
            "hover": hover,
            "animate": animate,
            "legend": legend,
            "legendFontSize": legend_font_size,
            "labelFontSize": label_font_size,
            "tickFontSize": tick_font_size,
            "title": title,
            "titleFontSize": title_font_size,
            "font": font,
            "bgcol": bg_col,
            "axisCol": axis_col,
        },
    )
