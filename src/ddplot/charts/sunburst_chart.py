from __future__ import annotations

import numpy as np

from .. import _r
from .._r import MISSING
from .._utils import ddplot_script, match_arg
from .._widget import Widget


def sunburst_chart(
    data,
    levels=MISSING,
    value=None,
    colors=None,
    value_format=",.0f",
    inner_radius=0.22,
    corner_radius=0,
    pad_angle=0,
    stroke_col="white",
    stroke_width=1,
    show_labels=True,
    label_rotate=("radial", "tangential"),
    label_font_size=11,
    label_col=None,
    root_label="Total",
    center_font_size=13,
    zoom=True,
    hover=True,
    animate=True,
    duration=750,
    title=None,
    title_font_size=16,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    text_col="black",
    width=None,
    height=None,
) -> Widget:
    """Create a zoomable sunburst chart.

    A sunburst chart displays hierarchical data as concentric rings. The centre
    represents the whole, each ring is one level of the hierarchy, and every
    sector's angle is proportional to its value. The look and feel is inspired
    by the sunburst series of Apache ECharts, reimplemented here in plain D3.

    The chart is interactive: hovering a sector highlights it together with its
    ancestors and shows a tooltip with its full path, value and shares;
    clicking a sector zooms into it (its children then fill the whole circle
    with a smooth arc transition) and clicking the centre zooms back out one
    level.

    Parameters
    ----------
    data
        The data frame containing the variables to consider.
    levels
        A list of column names that define the hierarchy, from the outermost
        category (inner ring) to the most detailed one (outer ring), e.g.
        ``["continent", "country"]``. A missing value (``None`` or ``""``) at
        some level ends that row's path early, which makes ragged hierarchies
        possible. Rows that share the same path are summed.
    value
        Optional. The name of a numeric (non-negative) column that determines
        the size of each sector. Defaults to ``None``, in which case each row
        counts as 1 (sector sizes are row counts).
    colors
        Optional. A list of colors, one per first-level category (recycled if
        needed). Deeper levels use progressively lighter shades of their branch
        color. Defaults to ``None``, which uses a built-in 10-color palette.
    value_format
        A d3-format specifier used to display values in the centre and the
        tooltip (e.g. ``",.0f"``, ``"$,.2s"``, ``".3~s"``). Defaults to
        ``",.0f"``.
    inner_radius
        Radius of the centre circle as a fraction of the chart's radius,
        between ``0`` and ``0.9``. The centre shows the current root and its
        value, and is clicked to zoom out. Defaults to ``0.22``.
    corner_radius
        Corner radius of the sectors in pixels. Defaults to ``0``.
    pad_angle
        Angular padding between sectors in radians (e.g. ``0.005``). Defaults
        to ``0``.
    stroke_col
        Color of the sector borders. Defaults to ``"white"``.
    stroke_width
        Width of the sector borders in pixels. Defaults to ``1``.
    show_labels
        Whether to display the sector labels. Labels are truncated or hidden
        automatically when a sector is too small. Defaults to ``True``.
    label_rotate
        Orientation of the sector labels: ``"radial"`` (default, along the
        radius) or ``"tangential"`` (along the arc).
    label_font_size
        Font size of the sector labels. Defaults to ``11``.
    label_col
        Optional. Color of the sector labels. Defaults to ``None``, which picks
        white or near-black automatically for contrast with each sector's fill.
    root_label
        Label shown in the centre (and used as the root name) when the chart is
        not zoomed. Defaults to ``"Total"``.
    center_font_size
        Maximum font size of the centre label. Defaults to ``13``.
    zoom
        Whether clicking a sector zooms into it and clicking the centre zooms
        out. Defaults to ``True``.
    hover
        Whether to highlight the hovered sector (and its ancestors) and show a
        tooltip. Defaults to ``True``.
    animate
        Whether the sectors sweep in with an entrance animation. Defaults to
        ``True``.
    duration
        Duration of the zoom transition in milliseconds. Defaults to ``750``.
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
        Color of the title and the centre label. Defaults to ``"black"``.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        An SVG sunburst chart.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    data = _r.as_df(data)
    if data is None:
        raise ValueError("'data' must be a data frame.")
    if levels is MISSING or levels is None or not _r.is_character_vec(levels) or _r.rlen(levels) == 0:
        raise ValueError("'levels' must be a character vector of one or more column names.")
    levels = list(_r.as_vec(levels))
    missing_cols = [c for c in _r.unique(levels) if c not in list(data.columns)]
    if missing_cols:
        raise ValueError("Column(s) not found in data: " + ", ".join(missing_cols))
    if len(set(levels)) != len(levels):
        raise ValueError("'levels' must not contain duplicates.")
    if value is not None:
        if not isinstance(value, str):
            raise ValueError("'value' must be a single column name.")
        if not _r.has_col(data, value):
            raise ValueError("Column '" + value + "' not found in data.")
        if not _r.is_numeric(_r.col(data, value)):
            raise ValueError("Column '" + value + "' must be numeric.")
        vals = _r.as_numeric(_r.col(data, value))
        if np.any(vals[~np.isnan(vals)] < 0):
            raise ValueError("Column '" + value + "' must contain non-negative values only.")
    label_rotate = match_arg(label_rotate, ["radial", "tangential"], "label_rotate")
    if not _r.is_number(inner_radius) or inner_radius < 0 or inner_radius > 0.9:
        raise ValueError("'inner_radius' must be a single number between 0 and 0.9.")
    if not _r.is_number(corner_radius) or corner_radius < 0:
        raise ValueError("'corner_radius' must be a single non-negative number.")
    if not _r.is_number(pad_angle) or pad_angle < 0:
        raise ValueError("'pad_angle' must be a single non-negative number (in radians).")
    if not _r.is_number(duration) or duration < 0:
        raise ValueError("'duration' must be a single non-negative number of milliseconds.")
    if not isinstance(value_format, str):
        raise ValueError("'value_format' must be a single d3-format string, e.g. ',.0f'.")
    if colors is not None and not _r.is_character_vec(colors):
        raise ValueError("'colors' must be a character vector of colors.")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    # Keep only the columns the chart needs; factors are sent as their labels.
    cols = _r.unique(levels + ([] if value is None else [value]))
    plot_data = data.loc[:, cols].reset_index(drop=True).copy()
    for lv in levels:
        plot_data[lv] = _r.as_character(plot_data[lv])
    return Widget(
        data=plot_data,
        scripts=ddplot_script("sunburstchart.js"),
        width=width,
        height=height,
        name="sunburst_chart",
        options={
            "levels": levels,
            "value": value,
            "colors": None if colors is None else (colors if isinstance(colors, dict) else _r.as_vec(colors)),
            "valueFormat": value_format,
            "innerRadius": inner_radius,
            "cornerRadius": corner_radius,
            "padAngle": pad_angle,
            "strokeCol": stroke_col,
            "strokeWidth": stroke_width,
            "showLabels": show_labels,
            "labelRotate": label_rotate,
            "labelFontSize": label_font_size,
            "labelCol": label_col,
            "rootLabel": root_label,
            "centerFontSize": center_font_size,
            "zoom": zoom,
            "hover": hover,
            "animate": animate,
            "duration": duration,
            "title": title,
            "titleFontSize": title_font_size,
            "font": font,
            "bgcol": bg_col,
            "textCol": text_col,
        },
    )
