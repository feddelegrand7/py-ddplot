from __future__ import annotations

from .. import _r
from .._utils import match_arg
from .._widget import Widget
from .line_chart import is_ts, line_widget


def stacked_area_chart(
    data,
    x=None,
    color_category=None,
    curve="curveLinear",
    stroke=None,
    stroke_width=1,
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
    opacity=0.85,
    axis_col="#333333",
    legend_box_size=None,
    legend_text_size=None,
    width=None,
    height=None,
    y=None,
    group=None,
    colors=None,
    position=("stacked", "percent"),
    controls=True,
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
    """Create an interactive stacked area chart

    Stacks several time series on top of each other, so you can read both the
    total and how each component contributes to it. Buttons on the chart switch
    between stacked values and shares of the total (100%). It shares the
    interactions of ``line_chart()``: a crosshair tooltip (every layer with its
    share, and the total), range buttons, a navigator, drag-to-zoom
    (double-click to reset), labels at the end of each layer and a legend:
    click an entry to hide a layer, double-click it to keep only that layer;
    the other layers re-stack.

    Series can be given as wide data (by default, every numeric column other
    than ``x``; or the columns named in ``y``), as long data (one ``y`` column
    and a ``group`` column), or as a data frame indexed by dates. Missing
    values count as zero when stacking, and negative values are stacked below
    zero.

    Parameters
    ----------
    data
        A data frame, or a pandas Series / data frame indexed by dates (a
        ``DatetimeIndex`` or a ``PeriodIndex``).
    x
        The time variable: a date, a date-time date-time, a "yyyy-mm-dd"
        character column or a number. Not needed when ``data`` is indexed by
        dates.
    color_category
        Optional. The name of a D3 categorical colour scheme (for example
        "Tableau10", "Set2" or "Accent", see
        <https://github.com/d3/d3-scale-chromatic#categorical>), used when
        ``colors`` is not given. Defaults to the ddplot palette.
    curve
        The curve type of the layers. Defaults to 'curveLinear';
        'curveMonotoneX' gives smooth layers that never cross. A complete list
        can be found here <https://github.com/d3/d3-shape#curves>.
    stroke
        Optional. The colour of the line drawn on top of every layer, for
        example "white" to separate the layers. Defaults to the colour of each
        layer.
    stroke_width
        The width of the line on top of every layer. Defaults to 1.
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
        The opacity of the layers (from 0 to 1). Defaults to 0.85.
    axis_col
        The color of the axis text, ticks and titles. Defaults to "#333333".
    legend_box_size
        Not used; kept for compatibility.
    legend_text_size
        Not used; kept for compatibility.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.
    y
        Optional. The value columns (wide data), or the single value column of
        long data with ``group``. When ``None``, every numeric column other
        than ``x`` is stacked.
    group
        Optional. For long data, the column whose values name the layers.
    colors
        Optional. Colours of the layers, a list (recycled) or a dict keyed by
        layer.
    position
        "stacked" (default) or "percent" (shares of the total). It can be
        changed from the chart when ``controls = True``.
    controls
        Boolean. Show the Stacked / 100% buttons. Defaults to ``True``.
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
        An interactive SVG stacked area chart.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    position = match_arg(position, ["stacked", "percent"], "position")
    if not _r.is_number(opacity) or opacity < 0 or opacity > 1:
        raise ValueError("'opacity' must be a single number between 0 and 1")
    if stroke_width is None:
        stroke_width = 1
    if not _r.is_number(stroke_width) or stroke_width < 0:
        raise ValueError("'stroke_width' must be a single number, 0 or more")
    if color_category is not None and not isinstance(color_category, str):
        raise ValueError("'color_category' must be the name of a D3 colour scheme, such as \"Tableau10\"")
    if not is_ts(data, x):
        df = _r.as_df(data)
        if df is None:
            raise ValueError("'data' must be a data frame or an mts object")
        if x is None or not _r.has_col(df, x):
            raise ValueError("Please check that x belongs to the specified data frame")
        if y is None:
            if group is not None:
                raise ValueError("with 'group', give the value column in 'y'")
            y = [c for c in df.columns if _r.is_numeric(df[c]) and c != x]
            if not y:
                raise ValueError("there is no numeric column to stack")
    return line_widget(
        data=data, x=x, y=y, group=group, colors=colors,
        stroke_width=1 if stroke_width == 0 else stroke_width, curve=curve,
        area=False, y_zero=True,
        legend=True if legend is None else legend,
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
            "kind": "stack",
            "stack": position,
            "stackControls": _r.is_true(controls),
            "areaOpacity": opacity,
            "lineColor": "none" if stroke_width == 0 else stroke,
            "colorScheme": color_category if colors is None else None,
        },
        name="stacked_area_chart",
    )
