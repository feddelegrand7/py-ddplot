from __future__ import annotations

from .. import _r
from .._utils import ddplot_script
from .._widget import Widget


def dumbbell_chart(
    data,
    x1,
    x2,
    y,
    x1_label=None,
    x2_label=None,
    col1="steelblue",
    col2="crimson",
    line_col="#aaaaaa",
    line_width=2,
    circle_radius=6,
    sort="none",
    x_title=None,
    x_title_font_size=13,
    title=None,
    title_font_size=16,
    x_font_size=11,
    y_font_size=11,
    legend=True,
    legend_font_size=11,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    axis_col="black",
    width=None,
    height=None,
) -> Widget:
    """Create a dumbbell chart.

    A dumbbell chart (also called a connected dot plot) displays two values per
    category as dots connected by a horizontal line. It is ideal for showing
    the change or gap between two groups, time points, or conditions across
    multiple categories - a clean alternative to grouped bar charts favoured by
    outlets such as the New York Times and The Economist.

    Parameters
    ----------
    data
        The data frame containing the variables to consider.
    x1
        The name of the column for the first value (left dot).
    x2
        The name of the column for the second value (right dot).
    y
        The name of the categorical column used as row labels.
    x1_label
        Legend label for the first value. Defaults to the value of ``x1``.
    x2_label
        Legend label for the second value. Defaults to the value of ``x2``.
    col1
        Color of the first dot. Defaults to ``"steelblue"``.
    col2
        Color of the second dot. Defaults to ``"crimson"``.
    line_col
        Color of the line connecting the two dots. Defaults to ``"#aaaaaa"``.
    line_width
        Width of the connecting line in pixels. Defaults to ``2``.
    circle_radius
        Radius of the dots in pixels. Defaults to ``6``.
    sort
        Whether to sort the rows. One of ``"none"`` (default), ``"ascending"``,
        or ``"descending"``, ordered by the ``x1`` value.
    x_title
        Optional. Title of the x-axis.
    x_title_font_size
        Font size of the x-axis title. Defaults to ``13``.
    title
        Optional. Title of the chart.
    title_font_size
        Font size of the chart title. Defaults to ``16``.
    x_font_size
        Font size of the x-axis tick labels. Defaults to ``11``.
    y_font_size
        Font size of the y-axis category labels. Defaults to ``11``.
    legend
        Whether to display a legend. Defaults to ``True``.
    legend_font_size
        Font size of the legend text. Defaults to ``11``.
    font
        The font family used for all text. Defaults to ``"Verdana, Geneva,
        Tahoma, sans-serif"``.
    bg_col
        Background color of the SVG. Defaults to ``"white"``.
    axis_col
        Color of axis lines, ticks, and labels. Defaults to ``"black"``.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        An SVG dumbbell chart.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame")
    for c in (x1, x2, y):
        if not _r.has_col(df, c):
            raise ValueError("Column '" + str(c) + "' not found in data.")
    for c in (x1, x2):
        if not _r.is_numeric(_r.col(df, c)):
            raise ValueError("Column '" + c + "' must be numeric.")
    if sort not in ("none", "ascending", "descending"):
        raise ValueError("'sort' must be one of 'none', 'ascending', or 'descending'.")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    return Widget(
        data=df,
        scripts=ddplot_script("dumbbellchart.js"),
        width=width,
        height=height,
        name="dumbbell_chart",
        options={
            "x1": x1,
            "x2": x2,
            "y": y,
            "x1Label": x1 if x1_label is None else x1_label,
            "x2Label": x2 if x2_label is None else x2_label,
            "col1": col1,
            "col2": col2,
            "lineCol": line_col,
            "lineWidth": line_width,
            "circleRadius": circle_radius,
            "sort": sort,
            "xtitle": x_title,
            "xtitleFontSize": x_title_font_size,
            "title": title,
            "titleFontSize": title_font_size,
            "xFontSize": x_font_size,
            "yFontSize": y_font_size,
            "legend": legend,
            "legendFontSize": legend_font_size,
            "font": font,
            "bgcol": bg_col,
            "axisCol": axis_col,
        },
    )
