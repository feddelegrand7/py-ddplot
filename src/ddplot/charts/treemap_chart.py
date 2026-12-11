from __future__ import annotations

import numpy as np

from .. import _r
from .._utils import ddplot_script
from .._widget import Widget


def treemap_chart(
    data,
    value,
    label,
    group=None,
    tile="squarify",
    padding=2,
    colors=None,
    value_format=",.0f",
    show_values=True,
    label_font_size=11,
    label_col=None,
    group_font_size=12,
    stroke_col="white",
    stroke_width=1,
    hover=True,
    legend=True,
    legend_font_size=11,
    title=None,
    title_font_size=16,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    text_col="black",
    width=None,
    height=None,
) -> Widget:
    """Create a treemap chart.

    A treemap displays hierarchical (or flat) part-to-whole data as a set of
    nested rectangles whose areas are proportional to a value. The technique
    was invented by Ben Shneiderman in the early 1990s and was made famous by
    SmartMoney's "Map of the Market" and by the New York Times' graphics of the
    US federal budget and spending. When a ``group`` column is supplied the
    chart becomes a two-level hierarchy: tiles are coloured by group and each
    group gets its own header and border. Hovering over a tile highlights it
    and shows a tooltip with its label, group, value and share of the total.

    Parameters
    ----------
    data
        The data frame containing the variables to consider.
    value
        The name of the numeric (non-negative) column that determines the area
        of each rectangle.
    label
        The name of the column used as the label of each rectangle (leaf).
    group
        Optional. The name of a categorical column used as the parent category
        of each rectangle. When supplied, rectangles are nested inside their
        group and coloured by group. Defaults to ``None``.
    tile
        The tiling algorithm. One of ``"squarify"`` (default), ``"binary"``,
        ``"slice"``, ``"dice"`` or ``"sliceDice"``.
    padding
        Padding in pixels between rectangles (and around groups). Defaults to
        ``2``.
    colors
        Optional. A list of colors. When ``group`` is supplied, one color is
        used per group; otherwise one color per rectangle. Colors are recycled
        if there are fewer colors than groups/rectangles. Defaults to ``None``,
        which uses D3's Tableau 10 palette.
    value_format
        A d3-format specifier used to display values in the labels and tooltip
        (e.g. ``",.0f"``, ``"$,.2s"``, ``".3~s"``). Defaults to ``",.0f"``.
    show_values
        Whether to display the formatted value under each label. Defaults to
        ``True``.
    label_font_size
        Font size of the rectangle labels. Labels are automatically truncated
        or hidden when a rectangle is too small to fit them. Defaults to
        ``11``.
    label_col
        Optional. Color of the rectangle labels. Defaults to ``None``, which
        picks white or near-black automatically for contrast with each
        rectangle's fill.
    group_font_size
        Font size of the group headers (only used when ``group`` is supplied).
        Defaults to ``12``.
    stroke_col
        Color of the rectangle borders. Defaults to ``"white"``.
    stroke_width
        Width of the rectangle borders in pixels. Defaults to ``1``.
    hover
        Whether to highlight the hovered rectangle and show a tooltip. Defaults
        to ``True``.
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
    text_col
        Color of the title and legend text. Defaults to ``"black"``.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        An SVG treemap chart.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame")
    for c in (value, label):
        if not _r.has_col(df, c):
            raise ValueError("Column '" + str(c) + "' not found in data.")
    if group is not None and not _r.has_col(df, group):
        raise ValueError("Column '" + str(group) + "' not found in data.")
    if not _r.is_numeric(_r.col(df, value)):
        raise ValueError("Column '" + value + "' must be numeric.")
    vals = _r.as_numeric(_r.col(df, value))
    if np.any(vals[~np.isnan(vals)] < 0):
        raise ValueError("Column '" + value + "' must contain non-negative values only.")
    if not isinstance(tile, str) or tile not in ("squarify", "binary", "slice", "dice", "sliceDice"):
        raise ValueError("'tile' must be one of 'squarify', 'binary', 'slice', 'dice', or 'sliceDice'.")
    if not _r.is_number(padding) or padding < 0:
        raise ValueError("'padding' must be a single non-negative number.")
    if not isinstance(value_format, str):
        raise ValueError("'value_format' must be a single d3-format string, e.g. ',.0f'.")
    if colors is not None and not _r.is_character_vec(colors):
        raise ValueError("'colors' must be a character vector of colors.")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    return Widget(
        data=df,
        scripts=ddplot_script("treemapchart.js"),
        width=width,
        height=height,
        name="treemap_chart",
        options={
            "value": value,
            "label": label,
            "group": group,
            "tile": tile,
            "padding": padding,
            "colors": None if colors is None else (colors if isinstance(colors, dict) else _r.as_vec(colors)),
            "valueFormat": value_format,
            "showValues": show_values,
            "labelFontSize": label_font_size,
            "labelCol": label_col,
            "groupFontSize": group_font_size,
            "strokeCol": stroke_col,
            "strokeWidth": stroke_width,
            "hover": hover,
            "legend": legend,
            "legendFontSize": legend_font_size,
            "title": title,
            "titleFontSize": title_font_size,
            "font": font,
            "bgcol": bg_col,
            "textCol": text_col,
        },
    )
