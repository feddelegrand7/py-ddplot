from __future__ import annotations

from .. import _r
from .._utils import ddplot_script, match_arg
from .._widget import Widget


def ridgeline_plot(
    data,
    x,
    group,
    bandwidth=None,
    kernel=("gaussian", "epanechnikov"),
    overlap=1.5,
    fill="steelblue",
    fill_opacity=0.8,
    line_col="#333333",
    line_width=1,
    sort=("none", "mean", "median"),
    stat=("none", "mean", "median"),
    stat_color="#d62728",
    hover=True,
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
    """Create a ridgeline plot (joy plot).

    A ridgeline plot (also known as a "joy plot") shows the distribution of a
    numeric variable for several groups as a stack of partially overlapping
    density curves that share a common x-axis. The nickname comes from the
    cover of Joy Division's 1979 album *Unknown Pleasures*, itself a
    reproduction of a 1970 plot of successive radio pulses from the first
    discovered pulsar. The format was popularised by Claus Wilke's ``ggridges``
    package and by FiveThirtyEight and The Washington Post graphics desks.

    Ridgeline plots are ideal for comparing the shape of many distributions at
    once (e.g. across months, categories, or experimental conditions) while
    using far less vertical space than a set of separate histograms.

    The kernel density estimates are computed in the browser. Ridges are drawn
    from the back (top) to the front (bottom), so lower ridges overlap the ones
    above them. Hovering a ridge (or its label) brings it to the front, dims
    the others, and shows a small label with the group's number of observations
    and mean.

    Parameters
    ----------
    data
        The data frame containing the variables to consider.
    x
        The name of the numeric column whose distribution is displayed.
    group
        The name of the categorical column used to split the data into one
        ridge per group. When the column is categorical, the order of its
        categories is used (unless ``sort`` is set).
    bandwidth
        Optional. The kernel bandwidth, expressed as the standard deviation of
        the kernel. When ``None`` (default), a single joint bandwidth is
        computed from the pooled data with Silverman's rule of thumb, so that
        all ridges are smoothed identically and remain comparable.
    kernel
        The smoothing kernel, either ``"gaussian"`` (default) or
        ``"epanechnikov"``.
    overlap
        How much each ridge may overlap the one above it, in units of the
        vertical distance between two consecutive baselines. The tallest peak
        of the chart reaches exactly ``overlap`` baselines up. Defaults to
        ``1.5``; use ``1`` for ridges that just touch and larger values for a
        more dramatic, Joy Division-like look.
    fill
        Fill color of the ridges. Either a single color (default
        ``"steelblue"``) applied to every ridge, a list of colors recycled over
        the groups (in their original order), or a dict whose keys are the
        group values.
    fill_opacity
        Fill opacity of the ridges (0 to 1). Defaults to ``0.8``.
    line_col
        Color of the density outline. Defaults to ``"#333333"``.
    line_width
        Width of the density outline in pixels. Defaults to ``1``.
    sort
        How to order the ridges from top to bottom. One of ``"none"`` (default,
        category order or order of appearance), ``"mean"``, or ``"median"``.
        When sorting, the group with the smallest mean/median is placed at the
        top.
    stat
        String. Draws a vertical line inside each ridge at the ``"mean"`` or
        ``"median"`` of its values. Defaults to ``"none"`` (no line).
    stat_color
        Color of the mean/median line. Defaults to ``"#d62728"``.
    hover
        Boolean. When ``True`` (default), hovering a ridge or its label raises
        and highlights it and shows its number of observations and mean.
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
        Font size of the group labels. Defaults to ``11``.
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
        An SVG ridgeline plot.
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
    if not _r.has_col(df, group):
        raise ValueError("Column '" + str(group) + "' not found in data.")
    if bandwidth is not None and (not _r.is_finite(bandwidth) or bandwidth <= 0):
        raise ValueError("'bandwidth' must be NULL or a single positive number.")
    if not _r.is_finite(overlap) or overlap <= 0:
        raise ValueError("'overlap' must be a single positive number.")
    if not _r.is_number(fill_opacity) or fill_opacity < 0 or fill_opacity > 1:
        raise ValueError("'fill_opacity' must be a single number between 0 and 1.")
    kernel = match_arg(kernel, ["gaussian", "epanechnikov"], "kernel")
    sort = match_arg(sort, ["none", "mean", "median"], "sort")
    stat = match_arg(stat, ["none", "mean", "median"], "stat")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    # Group order: factor levels if available, otherwise order of appearance.
    gv = _r.col(df, group)
    if _r.is_factor(gv):
        group_levels = _r.factor_levels(gv)
    else:
        group_levels = _r.unique(g for g in _r.as_character(gv) if g is not None)
    # Resolve 'fill' to one color per group (aligned with group_levels)
    if not _r.is_character_vec(fill) or _r.rlen(fill) == 0:
        raise ValueError("'fill' must be a character vector of colors.")
    if isinstance(fill, dict):
        missing_grps = [g for g in group_levels if g not in fill]
        if missing_grps:
            raise ValueError("'fill' is a named vector but has no color for group(s): " + ", ".join(missing_grps))
        fill = [fill[g] for g in group_levels]
    elif _r.rlen(fill) > 1:
        fill = _r.rep_len(fill, len(group_levels))
    else:
        fill = _r.as_vec(fill)[0]
    return Widget(
        data=df,
        scripts=ddplot_script("ridgelineplot.js"),
        width=width,
        height=height,
        name="ridgeline_plot",
        options={
            "x": x,
            "group": group,
            "groupLevels": group_levels,
            "bandwidth": bandwidth,
            "kernel": kernel,
            "overlap": overlap,
            "fill": fill,
            "fillOpacity": fill_opacity,
            "lineCol": line_col,
            "lineWidth": line_width,
            "sort": sort,
            "stat": stat,
            "statColor": stat_color,
            "hover": hover,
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
