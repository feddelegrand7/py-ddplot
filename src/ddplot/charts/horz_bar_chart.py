from __future__ import annotations

from .._utils import match_arg
from .._widget import Widget
from .bar_chart import _check_xy, bar_widget


def horz_bar_chart(
    data,
    label,
    value=None,
    fill=None,
    sort="none",
    padding_width=0.2,
    stroke=None,
    stroke_width=None,
    bg_col="white",
    value_ticks=None,
    value_font_size=11,
    label_font_size=12,
    value_title=None,
    value_title_font_size=13,
    label_title=None,
    label_title_font_size=13,
    font="Verdana, Geneva, Tahoma, sans-serif",
    title=None,
    title_font_size=20,
    opacity=1,
    axis_col="#333333",
    width=None,
    height=None,
    group=None,
    position=("grouped", "stacked", "percent"),
    agg=("sum", "mean", "median", "min", "max", "count"),
    labels=True,
    highlight=None,
    ref_lines=None,
    negative_fill=None,
    corner_radius=3,
    legend=None,
    controls=True,
    tooltip=True,
    animate=True,
    value_format=None,
    value_prefix="",
    value_suffix="",
    subtitle=None,
    subtitle_font_size=13,
    grid_col="#e9e9e9",
) -> Widget:
    """Create an interactive horizontal bar chart

    The horizontal version of ``bar_chart()``: categories are listed down the
    left side, which suits many categories and long labels. It has the same
    features (groups, stacking, aggregation, value labels, sorting and layout
    buttons, tooltips, legend); see ``bar_chart()`` for the interactions.

    Parameters
    ----------
    data
        The data frame containing the variables to consider.
    label
        The name of the categorical variable, listed on the y-axis.
    value
        The name of the numeric variable, plotted along the x-axis. When
        ``None``, the rows of each category are counted.
    fill
        The colour of the bars. A single colour, or, without ``group``, one
        colour per category (recycled; a dict maps colours to categories). With
        ``group``, one colour per group (a dict maps colours to groups).
        Defaults to a built-in palette.
    sort
        The initial order of the bars: ``"none"`` (default, the order of the
        data or of the categories), ``"ascending"`` or ``"descending"``.
        Descending puts the largest bar at the top.
    padding_width
        The space between bars, from 0 to 0.99. Defaults to 0.2.
    stroke
        Optional. The stroke colour of the bars.
    stroke_width
        Optional. The stroke width of the bars.
    bg_col
        The background color of the SVG. Defaults to "white".
    value_ticks
        Optional. The approximate number of value axis ticks.
    value_font_size
        The font size of the value axis labels. Defaults to 11.
    label_font_size
        The font size of the category labels. Defaults to 12.
    value_title
        Optional. The title of the value axis. Defaults to the name of
        ``value`` (or "Count"); use ``""`` to hide it.
    value_title_font_size
        The font size of the value axis title. Defaults to 13.
    label_title
        Optional. The title of the category axis, drawn above the labels.
    label_title_font_size
        The font size of the category axis title. Defaults to 13.
    font
        The font family to consider for the titles. Defaults to "Verdana,
        Geneva, Tahoma, sans-serif".
    title
        Optional. The title of the plot.
    title_font_size
        The font size of the plot title. Defaults to 20.
    opacity
        The opacity of the bars (from 0 to 1). Defaults to 1.
    axis_col
        The colour of the axes, labels and titles. Defaults to "#333333".
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.
    group
        Optional. The name of a column that splits each bar into groups (one
        colour per group, with a clickable legend).
    position
        How groups are drawn: ``"grouped"`` (default, side by side),
        ``"stacked"`` or ``"percent"`` (stacked to 100%). It can be changed
        from the chart when ``controls = True``.
    agg
        How rows with the same category (and group) are combined: ``"sum"``
        (default), ``"mean"``, ``"median"``, ``"min"``, ``"max"`` or
        ``"count"``. With one row per bar, every option but ``"count"`` returns
        the value itself.
    labels
        Boolean. Write the values on the bars (labels that do not fit are
        skipped). Defaults to ``True``.
    highlight
        Optional. A list of categories to emphasise; the other bars are drawn
        in grey (or faded, with ``group``).
    ref_lines
        Optional. Numeric values drawn as dashed reference lines across the
        bars (e.g. a target or an average); names are used as labels.
    negative_fill
        Optional. The colour of negative bars (without ``group``).
    corner_radius
        The radius of the rounded bar ends, in pixels. Defaults to 3; use 0 for
        square bars.
    legend
        Boolean. Show the legend. When ``None`` (default), it is shown when
        ``group`` is used.
    controls
        Boolean. Show the layout and sort buttons. Defaults to ``True``.
    tooltip
        Boolean. Show a tooltip on hover. Defaults to ``True``.
    animate
        Boolean. Animate the bars when the chart is first drawn. Defaults to
        ``True``.
    value_format
        Optional. A d3-format string for the values, e.g. ``",.0f"``, ``".1f"``
        or ``"~s"``.
    value_prefix
        Optional. Text added before or after every value, e.g. ``"$"`` or ``"
        km"``.
    value_suffix
        Optional. Text added before or after every value, e.g. ``"$"`` or ``"
        km"``.
    subtitle
        Optional. A subtitle drawn under the title.
    subtitle_font_size
        The font size of the subtitle. Defaults to 13.
    grid_col
        The colour of the grid lines. Defaults to "#e9e9e9"; use ``None`` to
        hide them.

    Returns
    -------
    ddplot.Widget
        An interactive SVG horizontal bar chart (an r2d3 htmlwidget).
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    data = _check_xy(data, label, value)
    return bar_widget(
        data=data, cat=label, val=value, orientation="horizontal",
        fill=fill, sort=sort, padding_width=padding_width,
        cat_font_size=label_font_size, val_font_size=value_font_size, val_ticks=value_ticks,
        cat_title=label_title, cat_title_font_size=label_title_font_size,
        val_title=value_title, val_title_font_size=value_title_font_size,
        title=title, title_font_size=title_font_size,
        subtitle=subtitle, subtitle_font_size=subtitle_font_size,
        stroke=stroke, stroke_width=stroke_width, font=font, bg_col=bg_col,
        opacity=opacity, axis_col=axis_col, grid_col=grid_col,
        width=width, height=height,
        group=group, position=match_arg(position, ["grouped", "stacked", "percent"], "position"),
        agg=match_arg(agg, ["sum", "mean", "median", "min", "max", "count"], "agg"),
        labels=labels, highlight=highlight, ref_lines=ref_lines,
        negative_fill=negative_fill, corner_radius=corner_radius, legend=legend,
        controls=controls, tooltip=tooltip, animate=animate,
        value_format=value_format, value_prefix=value_prefix, value_suffix=value_suffix,
        name="horz_bar_chart",
    )
