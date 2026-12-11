from __future__ import annotations

from .. import _r
from .._utils import match_arg
from .._widget import Widget
from .bar_chart import _check_xy, bar_widget


def lollipop_chart(
    data,
    x,
    y=None,
    sort="none",
    bg_col="white",
    x_ticks=None,
    y_ticks=None,
    x_font_size=11,
    y_font_size=11,
    font="Verdana, Geneva, Tahoma, sans-serif",
    x_title=None,
    x_title_font_size=13,
    y_title=None,
    y_title_font_size=13,
    title=None,
    title_font_size=20,
    line_stroke=None,
    line_stroke_width=2,
    circle_fill=None,
    circle_stroke=None,
    circle_stroke_width=1.5,
    circle_radius=6,
    axis_col="#333333",
    width=None,
    height=None,
    group=None,
    agg=("sum", "mean", "median", "min", "max", "count"),
    labels=True,
    highlight=None,
    ref_lines=None,
    negative_fill=None,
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
    opacity=1,
) -> Widget:
    """Create an interactive lollipop chart

    A lighter alternative to ``bar_chart()``: each value is drawn as a thin
    stem ending in a dot. The data can be one row per category, or raw rows
    that are aggregated for you (``agg``); leave ``y`` empty to count rows.
    With ``group``, each category gets one lollipop per group, side by side.
    Lollipops grow in when the chart is drawn, show their values, and can be
    re-sorted from the chart itself.

    Parameters
    ----------
    data
        The data frame containing the variables to consider.
    x
        The name of the categorical variable (one lollipop per value), plotted
        along the x-axis.
    y
        The name of the numeric variable, plotted along the y-axis. When
        ``None``, the rows of each category are counted.
    sort
        The initial order of the lollipops: ``"none"`` (default, the order of
        the data or of the categories), ``"ascending"`` or ``"descending"``.
        With ``group``, categories are sorted by their total.
    bg_col
        The background color of the SVG. Defaults to "white".
    x_ticks
        Not used; kept for compatibility.
    y_ticks
        Optional. The approximate number of y-axis ticks.
    x_font_size
        The font size of the category labels. Defaults to 11.
    y_font_size
        The font size of the value axis labels. Defaults to 11.
    font
        The font family to consider for the titles. Defaults to "Verdana,
        Geneva, Tahoma, sans-serif".
    x_title
        Optional. The title of the category axis.
    x_title_font_size
        The font size of the category axis title. Defaults to 13.
    y_title
        Optional. The title of the value axis, drawn above it. Defaults to the
        name of ``y`` (or "Count"); use ``""`` to hide it.
    y_title_font_size
        The font size of the value axis title. Defaults to 13.
    title
        Optional. The title of the plot.
    title_font_size
        The font size of the plot title. Defaults to 20.
    line_stroke
        Optional. The colour of the stems. Defaults to the colour of the dots.
    line_stroke_width
        The width of the stems, in pixels. Defaults to 2.
    circle_fill
        The colour of the dots. A single colour, or, without ``group``, one
        colour per category (recycled; a dict maps colours to categories). With
        ``group``, one colour per group (a dict maps colours to groups).
        Defaults to a built-in palette.
    circle_stroke
        Optional. The colour of the ring around the dots. Defaults to the
        background colour.
    circle_stroke_width
        The width of the ring around the dots. Defaults to 1.5.
    circle_radius
        The radius of the dots, in pixels. Defaults to 6. Dots are made smaller
        when there is not enough room for them.
    axis_col
        The colour of the axes, labels and titles. Defaults to "#333333".
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.
    group
        Optional. The name of a column that splits each category into groups,
        drawn side by side (one colour per group, with a clickable legend).
    agg
        How rows with the same category (and group) are combined: ``"sum"``
        (default), ``"mean"``, ``"median"``, ``"min"``, ``"max"`` or
        ``"count"``. With one row per bar, every option but ``"count"`` returns
        the value itself.
    labels
        Boolean. Write the values next to the dots (when every label fits).
        Defaults to ``True``.
    highlight
        Optional. A list of categories to emphasise; the other lollipops are
        drawn in grey (or faded, with ``group``).
    ref_lines
        Optional. Numeric values drawn as dashed reference lines across the
        bars (e.g. a target or an average); names are used as labels.
    negative_fill
        Optional. The colour of negative lollipops (without ``group``).
    legend
        Boolean. Show the legend. When ``None`` (default), it is shown when
        ``group`` is used.
    controls
        Boolean. Show the sort buttons. Defaults to ``True``.
    tooltip
        Boolean. Show a tooltip on hover. Defaults to ``True``.
    animate
        Boolean. Animate the lollipops when the chart is first drawn. Defaults
        to ``True``.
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
    opacity
        The opacity of the lollipops (from 0 to 1). Defaults to 1.

    Returns
    -------
    ddplot.Widget
        An interactive SVG lollipop chart (an r2d3 htmlwidget).
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.

    Notes
    -----
    **Interactions.** - Hover a lollipop to see its value, its share of the
    total and its rank; with ``group``, the tooltip lists every group for that
    category.

    - The buttons at the top right switch between the original order, largest
      first and smallest first.
    - Click a legend entry to hide or show a group, double-click it to isolate
      it. Hovering a legend entry highlights the group.
    """
    data = _check_xy(data, x, y)
    return lollipop_widget(
        data=data, cat=x, val=y, orientation="vertical", sort=sort,
        cat_font_size=x_font_size, val_font_size=y_font_size, val_ticks=y_ticks,
        cat_title=x_title, cat_title_font_size=x_title_font_size,
        val_title=y_title, val_title_font_size=y_title_font_size,
        title=title, title_font_size=title_font_size,
        subtitle=subtitle, subtitle_font_size=subtitle_font_size,
        line_stroke=line_stroke, line_stroke_width=line_stroke_width,
        circle_fill=circle_fill, circle_stroke=circle_stroke,
        circle_stroke_width=circle_stroke_width, circle_radius=circle_radius,
        font=font, bg_col=bg_col, opacity=opacity, axis_col=axis_col, grid_col=grid_col,
        width=width, height=height, group=group,
        agg=match_arg(agg, ["sum", "mean", "median", "min", "max", "count"], "agg"),
        labels=labels, highlight=highlight, ref_lines=ref_lines,
        negative_fill=negative_fill, legend=legend, controls=controls,
        tooltip=tooltip, animate=animate, value_format=value_format,
        value_prefix=value_prefix, value_suffix=value_suffix, name="lollipop_chart",
    )


def lollipop_widget(data, cat, val, orientation, sort,
                    cat_font_size, val_font_size, val_ticks,
                    cat_title, cat_title_font_size, val_title, val_title_font_size,
                    title, title_font_size, subtitle, subtitle_font_size,
                    line_stroke, line_stroke_width, circle_fill, circle_stroke,
                    circle_stroke_width, circle_radius,
                    font, bg_col, opacity, axis_col, grid_col, width, height,
                    group, agg, labels, highlight, ref_lines, negative_fill,
                    legend, controls, tooltip, animate,
                    value_format, value_prefix, value_suffix, name):
    """Shared builder for lollipop_chart() and horz_lollipop()."""
    if not _r.is_number(circle_radius) or circle_radius < 0:
        raise ValueError("'circle_radius' must be a non-negative number")
    if not _r.is_number(line_stroke_width) or line_stroke_width <= 0:
        raise ValueError("'line_stroke_width' must be a positive number")
    if not _r.is_number(circle_stroke_width) or circle_stroke_width < 0:
        raise ValueError("'circle_stroke_width' must be a non-negative number")
    if line_stroke is not None and _r.rlen(line_stroke) != 1:
        raise ValueError("'line_stroke' must be a single colour")
    return bar_widget(
        data=data, cat=cat, val=val, orientation=orientation,
        fill=circle_fill, sort=sort, padding_width=0.2,
        cat_font_size=cat_font_size, val_font_size=val_font_size, val_ticks=val_ticks,
        cat_title=cat_title, cat_title_font_size=cat_title_font_size,
        val_title=val_title, val_title_font_size=val_title_font_size,
        title=title, title_font_size=title_font_size,
        subtitle=subtitle, subtitle_font_size=subtitle_font_size,
        stroke=None, stroke_width=None, font=font, bg_col=bg_col,
        opacity=opacity, axis_col=axis_col, grid_col=grid_col,
        width=width, height=height,
        group=group, position="grouped", agg=agg,
        labels=labels, highlight=highlight, ref_lines=ref_lines,
        negative_fill=negative_fill, corner_radius=0, legend=legend,
        controls=controls, tooltip=tooltip, animate=animate,
        value_format=value_format, value_prefix=value_prefix, value_suffix=value_suffix,
        shape="lollipop", stem_width=line_stroke_width, stem_color=line_stroke,
        dot_radius=circle_radius, dot_stroke=circle_stroke,
        dot_stroke_width=circle_stroke_width, name=name,
    )
