from __future__ import annotations

from .. import _r
from .._utils import ddplot_script
from .._widget import Widget


def waterfall_chart(
    data,
    x,
    y,
    measure=None,
    positive_color="#4CAF50",
    negative_color="#F44336",
    total_color="#5C85D6",
    connector=True,
    connector_color="#aaaaaa",
    show_labels=True,
    label_font_size=10,
    title=None,
    title_font_size=16,
    x_title=None,
    x_title_font_size=13,
    y_title=None,
    y_title_font_size=13,
    x_font_size=11,
    y_font_size=11,
    opacity=1,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    axis_col="black",
    width=None,
    height=None,
) -> Widget:
    """Create an interactive waterfall chart.

    A waterfall chart shows how an initial value is built up or eroded by a
    series of positive and negative contributions to reach a final total. Each
    bar starts exactly where the previous one ended, making cumulative effects
    immediately visible. It is the standard chart for P&L decomposition, budget
    variance analysis, and any "what changed and why" narrative.

    Hovering over a bar shows a tooltip with the label, the delta value, and
    the running total at that point.

    Parameters
    ----------
    data
        The data frame containing the variables to consider.
    x
        The name of the column containing category labels.
    y
        The name of the column containing the delta values (positive for
        increases, negative for decreases).
    measure
        Optional. The name of a column that classifies each row as
        ``"relative"`` (default - a delta added to the running total) or
        ``"total"`` (a bar spanning from zero to the current running total,
        used for subtotals and the final total).
    positive_color
        Fill color for bars representing an increase. Defaults to
        ``"#4CAF50"``.
    negative_color
        Fill color for bars representing a decrease. Defaults to ``"#F44336"``.
    total_color
        Fill color for ``"total"`` measure bars. Defaults to ``"#5C85D6"``.
    connector
        Boolean. Whether to draw dashed connector lines between consecutive
        bars. Defaults to ``True``.
    connector_color
        Color of the connector lines. Defaults to ``"#aaaaaa"``.
    show_labels
        Boolean. Whether to display the delta value above or below each bar.
        Defaults to ``True``.
    label_font_size
        Font size of the bar value labels. Defaults to ``10``.
    title
        Optional. Title of the chart.
    title_font_size
        Font size of the chart title. Defaults to ``16``.
    x_title
        Optional. Title of the x-axis.
    x_title_font_size
        Font size of the x-axis title. Defaults to ``13``.
    y_title
        Optional. Title of the y-axis.
    y_title_font_size
        Font size of the y-axis title. Defaults to ``13``.
    x_font_size
        Font size of the x-axis tick labels. Defaults to ``11``.
    y_font_size
        Font size of the y-axis tick labels. Defaults to ``11``.
    opacity
        Opacity of the bars (0 to 1). Defaults to ``1``.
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
        An interactive SVG waterfall chart.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame")
    for c in (x, y):
        if not _r.has_col(df, c):
            raise ValueError("Column '" + str(c) + "' not found in data.")
    if not _r.is_numeric(_r.col(df, y)):
        raise ValueError("Column '" + y + "' must be numeric.")
    if measure is not None and not _r.has_col(df, measure):
        raise ValueError("Column '" + str(measure) + "' not found in data.")
    if measure is not None:
        vals = _r.as_character(_r.col(df, measure))
        bad = [v for v in _r.unique(vals) if v not in ("relative", "total")]
        if bad:
            raise ValueError("'measure' column may only contain 'relative' or 'total'. Found: "
                             + ", ".join("NA" if b is None else b for b in bad))
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    return Widget(
        data=df,
        scripts=ddplot_script("waterfallchart.js"),
        width=width,
        height=height,
        name="waterfall_chart",
        options={
            "x": x,
            "y": y,
            "measure": measure,
            "positiveColor": positive_color,
            "negativeColor": negative_color,
            "totalColor": total_color,
            "connector": connector,
            "connectorColor": connector_color,
            "showLabels": show_labels,
            "labelFontSize": label_font_size,
            "title": title,
            "titleFontSize": title_font_size,
            "xtitle": x_title,
            "xtitleFontSize": x_title_font_size,
            "ytitle": y_title,
            "ytitleFontSize": y_title_font_size,
            "xFontSize": x_font_size,
            "yFontSize": y_font_size,
            "opacity": opacity,
            "font": font,
            "bgcol": bg_col,
            "axisCol": axis_col,
        },
    )
