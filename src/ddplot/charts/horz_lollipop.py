from __future__ import annotations

from .._utils import match_arg
from .._widget import Widget
from .bar_chart import _check_xy
from .lollipop_chart import lollipop_widget


def horz_lollipop(
    data,
    label,
    value=None,
    sort="none",
    bg_col="white",
    value_ticks=None,
    label_ticks=None,
    value_font_size=11,
    label_font_size=12,
    font="Verdana, Geneva, Tahoma, sans-serif",
    value_title=None,
    value_title_font_size=13,
    label_title=None,
    label_title_font_size=13,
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
    """Create an interactive horizontal lollipop chart

    The horizontal version of ``lollipop_chart()``: categories are listed down
    the left side, which suits many categories and long labels. It has the same
    features (groups, aggregation, value labels, sort buttons, tooltips,
    legend); see ``lollipop_chart()`` for the interactions.

    Parameters
    ----------
    label
        The name of the categorical variable, listed on the y-axis.
    value
        The name of the numeric variable, plotted along the x-axis. When
        ``None``, the rows of each category are counted.
    sort
        The initial order of the lollipops: ``"none"`` (default, the order of
        the data or of the categories), ``"ascending"`` or ``"descending"``.
        Descending puts the largest value at the top.
    value_ticks
        Optional. The approximate number of value axis ticks.
    label_ticks
        Not used; kept for compatibility.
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
    group
        Optional. The name of a column that splits each category into groups,
        drawn side by side (one colour per group, with a clickable legend).
    labels
        Boolean. Write the values next to the dots (when every label fits).
        Defaults to ``True``.
    highlight
        Optional. A list of categories to emphasise; the other lollipops are
        drawn in grey (or faded, with ``group``).
    negative_fill
        Optional. The colour of negative lollipops (without ``group``).
    controls
        Boolean. Show the sort buttons. Defaults to ``True``.
    animate
        Boolean. Animate the lollipops when the chart is first drawn. Defaults
        to ``True``.
    opacity
        The opacity of the lollipops (from 0 to 1). Defaults to 1.

    Returns
    -------
    ddplot.Widget
        An interactive SVG horizontal lollipop chart (an r2d3 htmlwidget).
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    data = _check_xy(data, label, value)
    return lollipop_widget(
        data=data, cat=label, val=value, orientation="horizontal", sort=sort,
        cat_font_size=label_font_size, val_font_size=value_font_size, val_ticks=value_ticks,
        cat_title=label_title, cat_title_font_size=label_title_font_size,
        val_title=value_title, val_title_font_size=value_title_font_size,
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
        value_prefix=value_prefix, value_suffix=value_suffix, name="horz_lollipop",
    )
