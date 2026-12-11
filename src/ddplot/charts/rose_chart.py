from __future__ import annotations

import numpy as np

from .. import _r
from .._utils import ddplot_script, match_arg
from .._widget import Widget


def rose_chart(
    data,
    category,
    value,
    group=None,
    colors=None,
    sort=("none", "desc", "asc"),
    inner_radius=0,
    start_angle=0,
    pad_angle=0,
    corner_radius=0,
    opacity=0.9,
    stroke_col="white",
    stroke_width=1,
    grid_lines=4,
    grid_col="#e0e0e0",
    grid_font_size=10,
    show_labels=True,
    label_font_size=11,
    value_format=",.0f",
    hover=True,
    animate=True,
    legend=True,
    legend_font_size=11,
    title=None,
    title_font_size=16,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    axis_col="black",
    width=None,
    height=None,
) -> Widget:
    """Create a Nightingale rose chart.

    A Nightingale rose (also called a coxcomb or polar area chart) divides a
    circle into equal-angle wedges, one per category, and encodes each value by
    how far its wedge extends from the center. The form is credited to Florence
    Nightingale, who used it in 1858 to show that far more British soldiers in
    the Crimean War died of preventable disease than of wounds.

    Radii follow a square-root scale so that the *area* of each wedge, not its
    length, is proportional to the value, keeping the visual honest. When a
    ``group`` column is supplied, each wedge is split into stacked segments
    whose areas are again proportional to their values. Dashed radial grid
    circles carry value labels, and category labels sit outside the wedges. The
    look is inspired by the polar-interval "rose" chart of the AntV G2 library,
    reimplemented in plain D3.

    The chart is interactive: wedges grow out from the center on first render,
    hovering a wedge pops it outward and shows a tooltip (with a per-group
    breakdown when stacked), and, when stacked, hovering a legend entry focuses
    that group while clicking it toggles the group on or off.

    Parameters
    ----------
    data
        The data frame containing the variables to consider. Rows that share
        the same category (and group) are summed.
    category
        The name of the column holding the categories (one wedge per category).
        If it is a categorical column, its categories set the order of the
        wedges; otherwise they appear in the order found in the data.
    value
        The name of the numeric column holding the (non-negative) values.
    group
        Optional. The name of a categorical column used to split each wedge
        into stacked segments. If it is a categorical column, its categories
        set the stacking order (first category innermost). Defaults to
        ``None``.
    colors
        Optional. A list of colors, one per group when ``group`` is supplied,
        otherwise one per category (recycled if needed). A single color paints
        every wedge alike. Defaults to ``None``, which uses an AntV-style
        ten-color palette.
    sort
        How to order the wedges: ``"none"`` (data or category order, the
        default), ``"desc"`` or ``"asc"`` by category total.
    inner_radius
        Size of an empty hole in the middle, as a fraction of the outer radius
        (between 0 and 0.9). Defaults to ``0``.
    start_angle
        Angle, in degrees clockwise from 12 o'clock, at which the first wedge
        starts. Defaults to ``0``.
    pad_angle
        Gap between adjacent wedges, in radians. Defaults to ``0``.
    corner_radius
        Corner rounding of the wedges, in pixels. Defaults to ``0``.
    opacity
        Fill opacity of the wedges (0 to 1). Defaults to ``0.9``.
    stroke_col
        Color of the wedge outlines. Defaults to ``"white"``.
    stroke_width
        Width of the wedge outlines in pixels. Defaults to ``1``.
    grid_lines
        Approximate number of radial grid circles (value rings). Use ``0`` to
        hide them. Defaults to ``4``.
    grid_col
        Color of the grid circles and spokes. Defaults to ``"#e0e0e0"``.
    grid_font_size
        Font size of the grid value labels. Defaults to ``10``.
    show_labels
        Whether to display the category labels around the chart. Defaults to
        ``True``.
    label_font_size
        Font size of the category labels. Defaults to ``11``.
    value_format
        A d3-format specifier used to display values in the tooltip (e.g.
        ``",.0f"``, ``".1f"``, ``"$,.2s"``). Defaults to ``",.0f"``.
    hover
        Whether hovering a wedge pops it outward and shows a tooltip. Defaults
        to ``True``.
    animate
        Whether wedges grow out from the center on first render. Defaults to
        ``True``.
    legend
        Whether to display a legend of the groups (only used when ``group`` is
        supplied). Defaults to ``True``.
    legend_font_size
        Font size of the legend text. Defaults to ``11``.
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
        Color of the title, labels and grid value labels. Defaults to
        ``"black"``.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        An SVG Nightingale rose chart.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame.")
    for c in (category, value):
        if not _r.has_col(df, c):
            raise ValueError("Column '" + str(c) + "' not found in data.")
    if group is not None and not _r.has_col(df, group):
        raise ValueError("Column '" + str(group) + "' not found in data.")
    if not _r.is_numeric(_r.col(df, value)):
        raise ValueError("Column '" + value + "' must be numeric.")
    vals = _r.as_numeric(_r.col(df, value))
    if np.any(vals[~np.isnan(vals)] < 0):
        raise ValueError("Column '" + value + "' must contain non-negative values only.")
    sort = match_arg(sort, ["none", "desc", "asc"], "sort")

    def num1(v):
        return _r.is_number(v) and not _r.is_na(v)

    if not num1(inner_radius) or inner_radius < 0 or inner_radius > 0.9:
        raise ValueError("'inner_radius' must be a single number between 0 and 0.9.")
    if not num1(start_angle):
        raise ValueError("'start_angle' must be a single number (degrees).")
    if not num1(pad_angle) or pad_angle < 0:
        raise ValueError("'pad_angle' must be a single non-negative number (radians).")
    if not num1(corner_radius) or corner_radius < 0:
        raise ValueError("'corner_radius' must be a single non-negative number.")
    if not num1(opacity) or opacity < 0 or opacity > 1:
        raise ValueError("'opacity' must be a single number between 0 and 1.")
    if not num1(grid_lines) or grid_lines < 0:
        raise ValueError("'grid_lines' must be a single non-negative number.")
    if not isinstance(value_format, str):
        raise ValueError("'value_format' must be a single d3-format string, e.g. ',.0f'.")
    if colors is not None and not _r.is_character_vec(colors):
        raise ValueError("'colors' must be a character vector of colors.")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")

    def levels_of(s):
        return _r.all_levels(s) if _r.is_factor(s) else None

    return Widget(
        data=df,
        scripts=ddplot_script("rosechart.js"),
        width=width,
        height=height,
        name="rose_chart",
        options={
            "category": category,
            "value": value,
            "group": group,
            "categoryLevels": levels_of(_r.col(df, category)),
            "groupLevels": None if group is None else levels_of(_r.col(df, group)),
            "colors": None if colors is None else (colors if isinstance(colors, dict) else _r.as_vec(colors)),
            "sort": sort,
            "innerRadius": inner_radius,
            "startAngle": start_angle,
            "padAngle": pad_angle,
            "cornerRadius": corner_radius,
            "opacity": opacity,
            "strokeCol": stroke_col,
            "strokeWidth": stroke_width,
            "gridLines": grid_lines,
            "gridCol": grid_col,
            "gridFontSize": grid_font_size,
            "showLabels": show_labels,
            "labelFontSize": label_font_size,
            "valueFormat": value_format,
            "hover": hover,
            "animate": animate,
            "legend": legend,
            "legendFontSize": legend_font_size,
            "title": title,
            "titleFontSize": title_font_size,
            "font": font,
            "bgcol": bg_col,
            "axisCol": axis_col,
        },
    )
