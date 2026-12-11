from __future__ import annotations

import warnings

from .. import _r
from .._utils import ddplot_script
from .._widget import Widget


def slope_chart(
    data,
    start,
    end,
    group,
    start_label=None,
    end_label=None,
    color_by_direction=True,
    up_col="#1a9850",
    down_col="#d73027",
    flat_col="#888888",
    line_col="steelblue",
    highlight=None,
    muted_col="#cccccc",
    line_width=2,
    circle_radius=4,
    show_values=True,
    digits=None,
    label_font_size=11,
    header_font_size=13,
    title=None,
    title_font_size=16,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    axis_col="black",
    width=None,
    height=None,
) -> Widget:
    """Create a slope chart.

    A slope chart (or slopegraph) compares two values per category by placing
    them on two vertical axes, typically "before" and "after" or two years, and
    connecting them with a straight line. The steepness and direction of each
    line show at a glance which categories rose, which fell, and how their
    ranking changed. The form was popularised by Edward Tufte in *The Visual
    Display of Quantitative Information* (1983) and is a staple of the New York
    Times graphics desk.

    Each line is labelled with its category name and value at both ends; labels
    that would overlap are nudged apart vertically. Lines can be colored by
    direction (increase, decrease, no change), a subset of categories can be
    emphasised with ``highlight``, and hovering over a line fades the others.

    Parameters
    ----------
    data
        The data frame containing the variables to consider, in wide format
        (one row per category).
    start
        The name of the numeric column holding the values plotted on the left
        axis.
    end
        The name of the numeric column holding the values plotted on the right
        axis.
    group
        The name of the column holding the category labels (one line per
        category).
    start_label
        Header displayed above the left axis. Defaults to the value of
        ``start``.
    end_label
        Header displayed above the right axis. Defaults to the value of
        ``end``.
    color_by_direction
        Whether to color lines by direction of change (``up_col``,
        ``down_col``, ``flat_col``). If ``False``, every line uses
        ``line_col``. Defaults to ``True``.
    up_col
        Color of lines that increase. Defaults to ``"#1a9850"``.
    down_col
        Color of lines that decrease. Defaults to ``"#d73027"``.
    flat_col
        Color of lines with no change. Defaults to ``"#888888"``.
    line_col
        Color of all lines when ``color_by_direction = False``. Defaults to
        ``"steelblue"``.
    highlight
        Optional. A list of categories (values of the ``group`` column) to
        emphasise. All other lines are drawn in ``muted_col``. Defaults to
        ``None`` (no emphasis).
    muted_col
        Color of non-highlighted lines when ``highlight`` is used (their labels
        are drawn semi-transparent). Defaults to ``"#cccccc"``.
    line_width
        Width of the lines in pixels. Defaults to ``2``.
    circle_radius
        Radius of the end-point dots in pixels. Defaults to ``4``. Use ``0`` to
        hide the dots.
    show_values
        Whether to print the value next to each category label. Defaults to
        ``True``.
    digits
        Optional. Number of decimal places used to print the values. Defaults
        to ``None``, which prints the values as they are.
    label_font_size
        Font size of the category and value labels. Defaults to ``11``.
    header_font_size
        Font size of the two axis headers. Defaults to ``13``.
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
        Color of the two vertical axes, the headers, the title and the labels.
        Defaults to ``"black"``.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        An SVG slope chart.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame")
    for c in (start, end, group):
        if not _r.has_col(df, c):
            raise ValueError("Column '" + str(c) + "' not found in data.")
    for c in (start, end):
        if not _r.is_numeric(_r.col(df, c)):
            raise ValueError("Column '" + c + "' must be numeric.")
    if highlight is not None and not _r.is_character_vec(highlight):
        raise ValueError("'highlight' must be NULL or a character vector of categories.")
    hl = [] if highlight is None else list(_r.as_vec(highlight))
    if highlight is not None and not any(h in _r.as_character(_r.col(df, group)) for h in hl):
        warnings.warn("None of the 'highlight' values were found in column '" + group + "'.")
    if digits is not None and (not _r.is_number(digits) or digits < 0):
        raise ValueError("'digits' must be NULL or a single non-negative number.")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    return Widget(
        data=df,
        scripts=ddplot_script("slopechart.js"),
        width=width,
        height=height,
        name="slope_chart",
        options={
            "start": start,
            "end": end,
            "group": group,
            "startLabel": start if start_label is None else start_label,
            "endLabel": end if end_label is None else end_label,
            "colorByDirection": color_by_direction,
            "upCol": up_col,
            "downCol": down_col,
            "flatCol": flat_col,
            "lineCol": line_col,
            "highlight": hl,
            "mutedCol": muted_col,
            "lineWidth": line_width,
            "circleRadius": circle_radius,
            "showValues": show_values,
            "digits": digits,
            "labelFontSize": label_font_size,
            "headerFontSize": header_font_size,
            "title": title,
            "titleFontSize": title_font_size,
            "font": font,
            "bgcol": bg_col,
            "axisCol": axis_col,
        },
    )
