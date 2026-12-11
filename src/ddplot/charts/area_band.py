from __future__ import annotations

import numpy as np

from .. import _r
from .._widget import Widget
from .line_chart import line_widget


def area_band(
    data,
    x,
    y_lower,
    y_upper,
    fill=None,
    stroke=None,
    stroke_width=None,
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
    y=None,
    group=None,
    line_width=2,
    curve="curveLinear",
    y_zero=False,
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
    """Create an interactive band chart

    Draws a shaded band between a lower and an upper value over time, such as a
    daily minimum and maximum, a confidence or forecast interval, or a target
    range, optionally with a central line (``y``, for example the mean or the
    median). With ``group``, one band per group is drawn. It shares the
    interactions of ``line_chart()``: a crosshair tooltip showing each band's
    range, range buttons, a navigator, drag-to-zoom (double-click to reset) and
    a clickable legend.

    Parameters
    ----------
    data
        A data frame, or a pandas Series / data frame indexed by dates (a
        ``DatetimeIndex`` or a ``PeriodIndex``).
    x
        The time variable: a date, a date-time date-time, a "yyyy-mm-dd"
        character column or a number.
    y_lower
        The column holding the lower bound of the band.
    y_upper
        The column holding the upper bound of the band.
    fill
        The colour of the band (and of the central line). A single colour, or
        one colour per group (a dict maps colours to groups). Defaults to a
        built-in palette.
    stroke
        Optional. The colour of the band's outline. Without ``y``, the outline
        defaults to a faded line in the band's colour.
    stroke_width
        Optional. The width of the band's outline. Defaults to 1.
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
        Optional. The opacity of the band (from 0 to 1). Defaults to 0.3, or
        0.22 with a central line.
    axis_col
        The color of the axis text, ticks and titles. Defaults to "#333333".
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.
    y
        Optional. A column drawn as a line inside the band.
    group
        Optional. The column whose values name the bands (one band per value,
        long data).
    line_width
        The width of the central line. Defaults to 2.
    curve
        The line's curve type. A complete list can be found here
        <https://github.com/d3/d3-shape#curves>. Defaults to 'curveLinear';
        'curveMonotoneX' gives smooth lines that never overshoot the data.
    y_zero
        Boolean. Force the y axis to include 0. Defaults to ``False``.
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
        An interactive SVG band chart.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame")
    if not all(isinstance(c, str) and _r.has_col(df, c) for c in (x, y_lower, y_upper)):
        raise ValueError("Please check that x and y_lower and y_upper belong to the specified data frame")
    if opacity is not None and (not _r.is_number(opacity) or opacity < 0 or opacity > 1):
        raise ValueError("'opacity' must be a single number between 0 and 1")
    if stroke_width is not None and (not _r.is_number(stroke_width) or stroke_width < 0):
        raise ValueError("'stroke_width' must be a single number, 0 or more")
    if y is None:
        # band only: a value column with no values, named after the band
        y = ".range" if "Range" in list(df.columns) else "Range"
        df = df.copy()
        df[y] = np.nan
        band_opacity = 0.3 if opacity is None else opacity
    else:
        band_opacity = 0.22 if opacity is None else opacity
    return line_widget(
        data=df, x=x, y=y, group=group, lower=y_lower, upper=y_upper,
        colors=fill, stroke_width=line_width, curve=curve, y_zero=y_zero, legend=legend,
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
            "kind": "band",
            "bandOpacity": band_opacity,
            "bandStroke": "none" if stroke_width is not None and stroke_width == 0 else stroke,
            "bandStrokeWidth": stroke_width,
        },
        name="area_band",
    )
