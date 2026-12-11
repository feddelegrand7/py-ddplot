from __future__ import annotations

from .. import _r
from .._utils import ddplot_script, match_arg
from .._widget import Widget


def beeswarm_plot(
    data,
    x,
    group=None,
    tooltip=None,
    hover=True,
    animate=True,
    stat=("none", "mean", "median"),
    stat_color="#d62728",
    col="steelblue",
    color_palette="Tableau10",
    radius=4,
    opacity=0.75,
    stroke="white",
    stroke_width=0.5,
    x_title=None,
    x_title_font_size=13,
    title=None,
    title_font_size=16,
    x_font_size=11,
    y_font_size=11,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    axis_col="black",
    width=None,
    height=None,
) -> Widget:
    """Create a beeswarm plot.

    A beeswarm plot displays individual data points along a numeric axis,
    spreading them out so they do not overlap (like a swarm of bees). It is a
    transparent alternative to box plots or violin plots because every
    observation is visible. When a grouping variable is supplied, one swarm is
    drawn per group along the opposite axis.

    The layout is computed with a D3 force simulation that pulls each point
    toward its true value on the x-axis while resolving collisions so no two
    circles overlap.

    The plot is interactive: hovering a point highlights it while dimming the
    rest of the swarm, and (when ``tooltip`` columns are supplied) shows a
    tooltip with those columns' values. When a ``group`` is supplied, hovering
    a group label focuses that swarm and clicking a label toggles it on or off.
    An optional mean/median reference line can be drawn per swarm. The
    interactive behaviors are controlled by ``tooltip``, ``hover``,
    ``animate``, and ``stat``.

    Parameters
    ----------
    data
        The data frame containing the variables to consider.
    x
        The name of the numeric column whose distribution is displayed.
    group
        Optional. The name of a categorical column used to split the data into
        separate swarms. Defaults to ``None`` (single swarm).
    tooltip
        Optional. A column name, or a list of column names, whose values are
        shown in a tooltip when a point is hovered. Each column appears on its
        own line as ``"column: value"``. When ``None`` (default) no tooltip is
        shown.
    hover
        Boolean. When ``True`` (default), hovering a point enlarges it and dims
        the rest of the swarm to make it stand out.
    animate
        Boolean. When ``True`` (default), points grow into place with a short
        staggered entry animation on first render.
    stat
        String. Draws a reference line per swarm at the ``"mean"`` or
        ``"median"`` of the values. Defaults to ``"none"`` (no line).
    stat_color
        Color of the mean/median reference line and its label. Defaults to
        ``"#d62728"``.
    col
        Fill color of the points when no ``group`` is supplied. Defaults to
        ``"steelblue"``.
    color_palette
        D3 categorical color scheme used when ``group`` is supplied (e.g.
        ``"Tableau10"``, ``"Category10"``, ``"Set2"``). Defaults to
        ``"Tableau10"``.
    radius
        Radius of each point in pixels. Defaults to ``4``.
    opacity
        Fill opacity of the points (0 to 1). Defaults to ``0.75``.
    stroke
        Stroke color of the points. Defaults to ``"white"``.
    stroke_width
        Stroke width in pixels. Defaults to ``0.5``.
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
        Font size of the y-axis group labels. Defaults to ``11``.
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
        An SVG beeswarm plot.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame")
    if not _r.has_col(df, x):
        raise ValueError("Column '" + str(x) + "' not found in data.")
    if not _r.is_numeric(_r.col(df, x)):
        raise ValueError("Column '" + x + "' must be numeric.")
    if group is not None and not _r.has_col(df, group):
        raise ValueError("Column '" + str(group) + "' not found in data.")
    if tooltip is not None:
        missing_cols = [c for c in _r.unique(_r.as_vec(tooltip)) if c not in list(df.columns)]
        if missing_cols:
            raise ValueError("Column(s) not found in data: " + ", ".join(missing_cols))
    stat = match_arg(stat, ["none", "mean", "median"], "stat")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    return Widget(
        data=df,
        scripts=ddplot_script("beeswarmplot.js"),
        width=width,
        height=height,
        name="beeswarm_plot",
        options={
            "x": x,
            "group": group,
            "tooltip": tooltip,
            "hover": hover,
            "animate": animate,
            "stat": stat,
            "statColor": stat_color,
            "col": col,
            "colorPalette": color_palette,
            "radius": radius,
            "opacity": opacity,
            "stroke": stroke,
            "strokeWidth": stroke_width,
            "xtitle": x_title,
            "xtitleFontSize": x_title_font_size,
            "title": title,
            "titleFontSize": title_font_size,
            "xFontSize": x_font_size,
            "yFontSize": y_font_size,
            "font": font,
            "bgcol": bg_col,
            "axisCol": axis_col,
        },
    )
