from __future__ import annotations

from .. import _r
from .._widget import Widget
from .line_chart import line_widget


def area_chart(
    data,
    x=None,
    y=None,
    fill=None,
    stroke=None,
    stroke_width=2,
    x_ticks=None,
    y_ticks=None,
    x_title=None,
    x_title_font_size=13,
    y_title=None,
    y_title_font_size=13,
    title=None,
    title_font_size=20,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    opacity=None,
    axis_col="#333333",
    width=None,
    height=None,
    group=None,
    baseline=None,
    negative_fill=None,
    curve="curveLinear",
    points=False,
    y_zero=None,
    events=None,
    bands=None,
    h_lines=None,
    legend=None,
    end_labels=None,
    tooltip=True,
    navigator=True,
    range_buttons=True,
    zoom=True,
    animate=True,
    value_format=None,
    value_prefix="",
    value_suffix="",
    date_format=None,
    subtitle=None,
    subtitle_font_size=13,
    x_font_size=11,
    y_font_size=11,
    grid_col="#e9e9e9",
) -> Widget:
    """Create an interactive area chart

    An area chart for time series: the area under the line is filled with a
    soft gradient. It shares the interactions of ``line_chart()``: a crosshair
    tooltip, range buttons (1M, 6M, YTD, 1Y, ...), a navigator with a brush
    under the chart, drag-to-zoom (double-click to reset) and, with several
    series, a clickable legend and labels at the end of each area.

    With ``baseline``, the area is drawn between the line and that value
    instead of zero, and ``negative_fill`` colours the part below it, which
    suits anomalies, balances or profit and loss.

    The data can be one column (``y = "value"``), several columns (``y = ["a",
    "b"]``), long data with a ``group`` column, or a pandas Series / data frame
    indexed by dates passed directly as ``data``. Several series are drawn on
    top of each other; use ``stacked_area_chart()`` to stack them.

    Parameters
    ----------
    data
        A data frame, or a pandas Series / data frame indexed by dates (a
        ``DatetimeIndex`` or a ``PeriodIndex``).
    x
        The time variable: a date, a date-time date-time, a "yyyy-mm-dd"
        character column or a number. Not needed when ``data`` is indexed by
        dates.
    y
        The value variable(s): one column name, or several to draw one area per
        column.
    fill
        The colour of the area (and of its line). A single colour, or one
        colour per series (a dict maps colours to series). Defaults to a
        built-in palette.
    stroke
        Optional. The colour of the line on top of the area. Defaults to the
        colour of the area.
    stroke_width
        The width of the line on top of the area. Defaults to 2; use 0 to hide
        the line.
    x_ticks
        Optional. The approximate number of x-axis ticks.
    y_ticks
        Optional. The approximate number of y-axis ticks.
    x_title
        Optional. The title of the x-axis.
    x_title_font_size
        The font size of the x-axis title. Defaults to 13.
    y_title
        Optional. The title of the y-axis, shown above the axis.
    y_title_font_size
        The font size of the y-axis title. Defaults to 13.
    title
        Optional. The title of the plot.
    title_font_size
        The font size of the plot title. Defaults to 20.
    font
        The font family to consider for the titles. Defaults to "Verdana,
        Geneva, Tahoma, sans-serif".
    bg_col
        The background color of the SVG. Defaults to "white".
    opacity
        Optional. The opacity of the area fill (from 0 to 1). When ``None``
        (default), the area is filled with a gradient that fades towards the
        axis.
    axis_col
        The color of the axis text, ticks and titles. Defaults to "#333333".
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.
    group
        Optional. For long data, the column whose values name the series (one
        area per value).
    baseline
        Optional. A number: the area is drawn between the line and this value
        instead of zero.
    negative_fill
        Optional. With ``baseline``, the colour of the area (and line) below
        the baseline.
    curve
        The line's curve type. A complete list can be found here
        <https://github.com/d3/d3-shape#curves>. Defaults to 'curveLinear';
        'curveMonotoneX' gives smooth lines that never overshoot the data.
    points
        Boolean. Draw a marker on every data point. Defaults to ``False``.
    y_zero
        Boolean. Force the y axis to include 0. When ``None`` (default), it
        does unless ``baseline`` is given.
    events
        Optional. Dates to mark with a vertical line: either a list of dates, a
        dict mapping labels to dates or a data frame whose first column holds
        the dates and whose second column (optional) holds labels.
    bands
        Optional. Periods to shade, as a data frame whose first two columns are
        the start and end dates. An optional third column holds the labels and
        an optional fourth column the fill colors.
    h_lines
        Optional. Numeric reference values drawn as horizontal dashed lines
        (names are used as labels). Only drawn when ``transform = "none"``.
    legend
        Boolean. Show the interactive legend (click to hide or show a series,
        double-click to isolate it). When ``None`` (default), the legend is
        shown when there are two series or more.
    end_labels
        Boolean. Label each line at its last visible point. When ``None``
        (default), labels are shown when there are two series or more.
    tooltip
        Boolean. Show the crosshair and the tooltip on hover. Defaults to
        ``True``.
    navigator
        Boolean. Show the navigator (a miniature of the full series with a
        brush to select the visible range) under the chart. Defaults to
        ``True``; it is hidden automatically on very short charts.
    range_buttons
        Boolean. Show range buttons (1M, 6M, YTD, 1Y, 5Y, All, ...), chosen
        from the length and frequency of the data. Only used with dates.
        Defaults to ``True``.
    zoom
        Boolean. Drag horizontally on the chart to zoom into a range;
        double-click to reset. Defaults to ``True``.
    animate
        Boolean. Draw the lines in with an animation on first render. Defaults
        to ``True``.
    value_format
        Optional. A d3-format string for values in the tooltip (see
        <https://github.com/d3/d3-format>). Defaults to ",.2~f", or "+.2~%"
        with ``transform = "percent"``.
    value_prefix
        Optional. Text placed before and after the values on the y axis and in
        the tooltip, for example "$" or " km".
    value_suffix
        Optional. Text placed before and after the values on the y axis and in
        the tooltip, for example "$" or " km".
    date_format
        Optional. A d3-time-format string for the date in the tooltip (see
        <https://github.com/d3/d3-time-format>). When ``None`` (default), it is
        picked from the frequency of the data (yearly, quarterly, monthly,
        daily or intraday).
    subtitle
        Optional. A subtitle shown under the title.
    subtitle_font_size
        The font size of the subtitle. Defaults to 13.
    x_font_size
        The font size of the axis tick labels. Defaults to 11.
    y_font_size
        The font size of the axis tick labels. Defaults to 11.
    grid_col
        The color of the horizontal grid lines. Defaults to "#e9e9e9".

    Returns
    -------
    ddplot.Widget
        An interactive SVG area chart.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    if baseline is not None and not _r.is_finite(baseline):
        raise ValueError("'baseline' must be a single number")
    if opacity is not None and (not _r.is_number(opacity) or opacity < 0 or opacity > 1):
        raise ValueError("'opacity' must be a single number between 0 and 1")
    if stroke_width is None:
        stroke_width = 2
    if not _r.is_number(stroke_width) or stroke_width < 0:
        raise ValueError("'stroke_width' must be a single number, 0 or more")
    if y_zero is None:
        y_zero = baseline is None
    return line_widget(
        data=data, x=x, y=y, group=group, colors=fill,
        stroke_width=1 if stroke_width == 0 else stroke_width, curve=curve,
        area=True, points=points, y_zero=y_zero, legend=legend,
        events=events, bands=bands, h_lines=h_lines,
        end_labels=end_labels, tooltip=tooltip, navigator=navigator,
        range_buttons=range_buttons, zoom=zoom, animate=animate,
        value_format=value_format, value_prefix=value_prefix, value_suffix=value_suffix,
        date_format=date_format, x_ticks=x_ticks, y_ticks=y_ticks,
        x_title=x_title, x_title_font_size=x_title_font_size,
        y_title=y_title, y_title_font_size=y_title_font_size,
        title=title, title_font_size=title_font_size,
        subtitle=subtitle, subtitle_font_size=subtitle_font_size,
        x_font_size=x_font_size, y_font_size=y_font_size, font=font,
        bg_col=bg_col, grid_col=grid_col, axis_col=axis_col,
        width=width, height=height,
        extra={
            "kind": "area",
            "areaOpacity": opacity,
            "lineColor": "none" if stroke_width == 0 else stroke,
            "baseline": baseline,
            "negativeFill": negative_fill,
        },
        name="area_chart",
    )
