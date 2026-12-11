from __future__ import annotations

import warnings

import numpy as np
import pandas as pd

from .. import _r
from .._utils import ddplot_script, match_arg
from .._widget import Widget


def radial_bar_chart(
    data,
    label,
    value,
    max=100,
    start_angle=0,
    end_angle=270,
    colors=None,
    track_col="#ececec",
    hollow=0.35,
    ring_gap=0.3,
    rounded_caps=True,
    show_labels=True,
    show_values=True,
    label_font_size=12,
    center_value=("average", "total", "none"),
    center_label=None,
    center_font_size=None,
    value_format=",.0f",
    suffix=None,
    hover=True,
    animate=True,
    duration=1200,
    title=None,
    title_font_size=16,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    text_col="#333333",
    width=None,
    height=None,
) -> Widget:
    """Create a radial bar chart.

    A radial bar chart (sometimes called a multi-ring progress chart or
    "activity rings") draws each category as a concentric circular track. A
    faint background track shows the full scale, and a colored arc with rounded
    ends sweeps along it in proportion to the category's value relative to
    ``max``. It is a compact way to compare a handful of progress or completion
    rates. The look is inspired by the radialBar chart of the ApexCharts
    JavaScript library, reimplemented here in plain D3.

    The first row of ``data`` is drawn as the outermost ring. The arcs sweep in
    on load, each ring is labelled at the start of its track, and the center
    shows the average (or total) of the values. Hovering a ring highlights it,
    replaces the center text with that ring's name and value, and shows a
    tooltip.

    By default the rings cover 270 degrees (``start_angle = 0``, ``end_angle =
    270``), leaving the top-left quadrant free for the ring labels. Angles are
    in degrees, measured clockwise from 12 o'clock. Use ``end_angle = 360`` for
    full circles (labels then follow the curve of each track), or for example
    ``start_angle = -90, end_angle = 90`` for a semicircle gauge.

    Parameters
    ----------
    data
        The data frame containing the variables to consider (one row per ring).
    label
        The name of the column holding the ring labels.
    value
        The name of the numeric (non-negative) column holding the ring values.
    max
        The value that corresponds to a full sweep of the track. Values above
        ``max`` are capped at a full sweep (with a warning). Defaults to
        ``100``.
    start_angle
        Angle in degrees at which every track starts, measured clockwise from
        12 o'clock. Defaults to ``0``.
    end_angle
        Angle in degrees at which every track ends. Must be greater than
        ``start_angle`` and at most ``start_angle + 360``. Defaults to ``270``.
    colors
        Optional. A list of colors, one per ring (recycled if shorter).
        Defaults to ``None``, which uses a built-in palette.
    track_col
        Color of the background tracks. Defaults to ``"#ececec"``.
    hollow
        Size of the empty center as a fraction (0 to 0.9) of the outer radius.
        Defaults to ``0.35``.
    ring_gap
        Fraction (0 to 0.9) of each ring's band left empty between neighbouring
        tracks. Defaults to ``0.3``.
    rounded_caps
        Whether the arcs (and partial tracks) have rounded ends. Defaults to
        ``True``.
    show_labels
        Whether to label each ring at the start of its track. Defaults to
        ``True``.
    show_values
        Whether to append the formatted value to each ring label (e.g.
        ``"Vimeo: 76%"``). Defaults to ``True``.
    label_font_size
        Font size of the ring labels. Defaults to ``12``.
    center_value
        What to show in the center when nothing is hovered: ``"average"``
        (default), ``"total"`` or ``"none"``.
    center_label
        Optional. Text shown above the center value. Defaults to ``"Average"``
        or ``"Total"`` depending on ``center_value``.
    center_font_size
        Optional. Font size of the big center value. Defaults to ``None``,
        which sizes it to fit the hollow.
    value_format
        A d3-format specifier used to display values. Defaults to ``",.0f"``.
    suffix
        Optional. Text appended to every displayed value. Defaults to ``None``,
        which uses ``"%"`` when ``max = 100`` and nothing otherwise.
    hover
        Whether hovering a ring highlights it, updates the center text and
        shows a tooltip. Defaults to ``True``.
    animate
        Whether the arcs sweep in on first render. Defaults to ``True``.
    duration
        Duration of the sweep animation in milliseconds. Defaults to ``1200``.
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
        Color of the title, labels and center text. Defaults to ``"#333333"``.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        An SVG radial bar chart.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame.")
    if len(df) == 0:
        raise ValueError("'data' must contain at least one row.")
    for c in (label, value):
        if not _r.has_col(df, c):
            raise ValueError("Column '" + str(c) + "' not found in data.")
    if not _r.is_numeric(_r.col(df, value)):
        raise ValueError("Column '" + value + "' must be numeric.")
    vals = _r.as_numeric(_r.col(df, value))
    ok = vals[~np.isnan(vals)]
    if np.any(ok < 0):
        raise ValueError("Column '" + value + "' must contain non-negative values only.")
    if not _r.is_finite(max) or max <= 0:
        raise ValueError("'max' must be a single positive number.")
    if np.any(ok > max):
        warnings.warn("Some values of '" + value + "' exceed 'max' (" + _r.num_str(max)
                      + "); their arcs are capped at a full sweep.")
    if not _r.is_finite(start_angle):
        raise ValueError("'start_angle' must be a single number (degrees).")
    if not _r.is_finite(end_angle):
        raise ValueError("'end_angle' must be a single number (degrees).")
    if end_angle <= start_angle:
        raise ValueError("'end_angle' must be greater than 'start_angle'.")
    if end_angle - start_angle > 360:
        raise ValueError("'end_angle' - 'start_angle' must not exceed 360 degrees.")
    if not _r.is_number(hollow) or hollow < 0 or hollow > 0.9:
        raise ValueError("'hollow' must be a single number between 0 and 0.9.")
    if not _r.is_number(ring_gap) or ring_gap < 0 or ring_gap > 0.9:
        raise ValueError("'ring_gap' must be a single number between 0 and 0.9.")
    if colors is not None and not _r.is_character_vec(colors):
        raise ValueError("'colors' must be NULL or a character vector of colors.")
    center_value = match_arg(center_value, ["average", "total", "none"], "center_value")
    if not isinstance(value_format, str):
        raise ValueError("'value_format' must be a single d3-format string, e.g. ',.0f'.")
    if suffix is not None and not isinstance(suffix, str):
        raise ValueError("'suffix' must be NULL or a single character string.")
    if center_font_size is not None and (not _r.is_number(center_font_size) or center_font_size <= 0):
        raise ValueError("'center_font_size' must be NULL or a single positive number.")
    if not _r.is_number(duration) or duration < 0:
        raise ValueError("'duration' must be a single non-negative number (milliseconds).")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    if suffix is None:
        suffix = "%" if max == 100 else ""
    if center_label is None:
        center_label = {"average": "Average", "total": "Total", "none": ""}[center_value]
    return Widget(
        data=pd.DataFrame({
            "label": _r.as_character(_r.col(df, label)),
            "value": _r.col(df, value).reset_index(drop=True),
        }),
        scripts=ddplot_script("radialbarchart.js"),
        width=width,
        height=height,
        name="radial_bar_chart",
        options={
            "max": max,
            "startAngle": start_angle,
            "endAngle": end_angle,
            "colors": None if colors is None else (colors if isinstance(colors, dict) else _r.as_vec(colors)),
            "trackCol": track_col,
            "hollow": hollow,
            "ringGap": ring_gap,
            "roundedCaps": rounded_caps,
            "showLabels": show_labels,
            "showValues": show_values,
            "labelFontSize": label_font_size,
            "centerValue": center_value,
            "centerLabel": center_label,
            "centerFontSize": center_font_size,
            "valueFormat": value_format,
            "suffix": suffix,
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
