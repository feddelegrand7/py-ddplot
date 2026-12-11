from __future__ import annotations

import numpy as np

from .. import _r
from .._utils import ddplot_script, match_arg
from .._widget import Widget


def violin_plot(
    data,
    y,
    group=None,
    bandwidth=None,
    span=("soft", "hard"),
    scale=("width", "count"),
    box=True,
    mean_line=False,
    points=("outliers", "all", "none"),
    jitter=0.6,
    point_radius=2.5,
    point_opacity=0.7,
    sort=("none", "mean", "median"),
    color_palette="Category10",
    fill_opacity=0.5,
    line_width=1.5,
    violin_width=0.8,
    hover=True,
    animate=True,
    y_title=None,
    y_title_font_size=13,
    x_title=None,
    x_title_font_size=13,
    title=None,
    title_font_size=16,
    x_font_size=11,
    y_font_size=11,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    axis_col="black",
    grid_col="#e6e6e6",
    width=None,
    height=None,
) -> Widget:
    """Create a violin plot.

    A violin plot shows the distribution of a numeric variable for one or
    several groups. Each group is drawn as a mirrored kernel density estimate
    (the "violin"), so the width of the shape at a given value is proportional
    to how many observations lie around it. Violin plots reveal features that a
    box plot hides, such as multi-modality or skewness, while an inner box plot
    keeps the familiar summary statistics in view. The look and feel is
    inspired by the violin traces of the Plotly.js library.

    The kernel density estimates are computed in the browser with a Gaussian
    kernel. By default each violin gets its own bandwidth, computed with
    Silverman's rule of thumb.

    The plot is interactive: hovering a violin dims the others, draws a
    horizontal spike line at the cursor (with its value tagged on the y-axis)
    and shows a tooltip with the group's summary statistics (n, min, q1,
    median, q3, max and mean). Hovering a raw point shows its value.

    Parameters
    ----------
    data
        The data frame containing the variables to consider.
    y
        The name of the numeric column whose distribution is displayed.
    group
        Optional. The name of a categorical column used to split the data into
        one violin per group. When the column is categorical, the order of its
        categories is used (unless ``sort`` is set). Defaults to ``None`` (a
        single violin).
    bandwidth
        Optional. The kernel bandwidth, expressed as the standard deviation of
        the Gaussian kernel, applied to every violin. When ``None`` (default),
        each violin uses its own bandwidth computed with Silverman's rule of
        thumb.
    span
        How far the density extends. ``"soft"`` (default) extends each violin
        two bandwidths beyond its minimum and maximum so the tails fade out
        smoothly; ``"hard"`` cuts the violin at the observed minimum and
        maximum.
    scale
        How the violin widths are scaled. ``"width"`` (default) gives every
        violin the same maximum width; ``"count"`` makes the width proportional
        to the number of observations, so larger groups look larger.
    box
        Boolean. When ``True`` (default), an inner box plot is drawn inside
        each violin: a box from the first to the third quartile, a white median
        line, and whiskers reaching the most extreme values within 1.5 IQR.
    mean_line
        Boolean. When ``True``, a dashed line is drawn across each violin at
        the mean. Defaults to ``False``.
    points
        Which raw observations to draw on top of the violins: ``"outliers"``
        (default, values beyond the whiskers), ``"all"``, or ``"none"``.
    jitter
        Horizontal spread of the points, as a fraction (0 to 1) of the violin's
        width at the point's value. Points therefore always stay inside their
        violin. Defaults to ``0.6``. Use ``0`` to align them on the center
        line.
    point_radius
        Radius of the points in pixels. Defaults to ``2.5``.
    point_opacity
        Fill opacity of the points (0 to 1). Defaults to ``0.7``.
    sort
        How to order the violins from left to right. One of ``"none"``
        (default, category order or order of appearance), ``"mean"``, or
        ``"median"`` (ascending).
    color_palette
        The violin colors. Either the name of a D3 categorical color scheme
        (e.g. ``"Category10"``, the default, which is also Plotly's classic
        colorway, ``"Tableau10"``, ``"Set2"``), a single color applied to every
        violin, a list of colors recycled over the groups (in their original
        order), or a dict whose keys are the group values.
    fill_opacity
        Fill opacity of the violins (0 to 1). Defaults to ``0.5``.
    line_width
        Width of the violin outline in pixels. Defaults to ``1.5``.
    violin_width
        Maximum width of a violin, as a fraction (0 to 1] of the space allotted
        to each group. Defaults to ``0.8``.
    hover
        Boolean. When ``True`` (default), hovering a violin highlights it and
        shows a tooltip with its summary statistics.
    animate
        Boolean. When ``True`` (default), the violins grow from their center
        line and the points fade in on first render.
    y_title
        Optional. Title of the y-axis.
    y_title_font_size
        Font size of the y-axis title. Defaults to ``13``.
    x_title
        Optional. Title of the x-axis.
    x_title_font_size
        Font size of the x-axis title. Defaults to ``13``.
    title
        Optional. Title of the chart.
    title_font_size
        Font size of the chart title. Defaults to ``16``.
    x_font_size
        Font size of the group labels. Defaults to ``11``. Labels are rotated
        automatically when they do not fit.
    y_font_size
        Font size of the y-axis tick labels. Defaults to ``11``.
    font
        The font family used for all text. Defaults to ``"Verdana, Geneva,
        Tahoma, sans-serif"``.
    bg_col
        Background color of the SVG. Defaults to ``"white"``.
    axis_col
        Color of axis lines, ticks, and labels. Defaults to ``"black"``.
    grid_col
        Color of the horizontal grid lines. Defaults to ``"#e6e6e6"``. Use
        ``"none"`` to hide them.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        An SVG violin plot.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame.")
    if not isinstance(y, str):
        raise ValueError("'y' must be a single column name.")
    if not _r.has_col(df, y):
        raise ValueError("Column '" + y + "' not found in data.")
    if not _r.is_numeric(_r.col(df, y)):
        raise ValueError("Column '" + y + "' must be numeric.")
    if not np.isfinite(_r.as_numeric(_r.col(df, y))).any():
        raise ValueError("Column '" + y + "' has no finite values to plot.")
    if group is not None:
        if not isinstance(group, str):
            raise ValueError("'group' must be NULL or a single column name.")
        if not _r.has_col(df, group):
            raise ValueError("Column '" + group + "' not found in data.")
    if bandwidth is not None and (not _r.is_finite(bandwidth) or bandwidth <= 0):
        raise ValueError("'bandwidth' must be NULL or a single positive number.")
    for name, v in (("box", box), ("mean_line", mean_line), ("hover", hover), ("animate", animate)):
        if not _r.is_bool(v):
            raise ValueError("'" + name + "' must be TRUE or FALSE.")
    for name, v in (("jitter", jitter), ("point_opacity", point_opacity), ("fill_opacity", fill_opacity)):
        if not _r.is_finite(v) or v < 0 or v > 1:
            raise ValueError("'" + name + "' must be a single number between 0 and 1.")
    if not _r.is_finite(violin_width) or violin_width <= 0 or violin_width > 1:
        raise ValueError("'violin_width' must be a single number greater than 0 and at most 1.")
    if not _r.is_finite(point_radius) or point_radius <= 0:
        raise ValueError("'point_radius' must be a single positive number.")
    if not _r.is_finite(line_width) or line_width < 0:
        raise ValueError("'line_width' must be a single non-negative number.")
    span = match_arg(span, ["soft", "hard"], "span")
    scale = match_arg(scale, ["width", "count"], "scale")
    points = match_arg(points, ["outliers", "all", "none"], "points")
    sort = match_arg(sort, ["none", "mean", "median"], "sort")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    # Group order: factor levels if available, otherwise order of appearance.
    if group is not None:
        gv = _r.col(df, group)
        if _r.is_factor(gv):
            group_levels = _r.factor_levels(gv)
        else:
            group_levels = _r.unique(g for g in _r.as_character(gv) if g is not None)
    else:
        group_levels = []
    # A single string (D3 scheme name or one color) is passed as is and resolved
    # in JS; a vector becomes one color per group.
    cp = _r.as_vec(color_palette)
    if not _r.is_character_vec(color_palette) or len(cp) == 0 or any(c is None for c in cp):
        raise ValueError("'color_palette' must be a D3 scheme name or a character vector of colors.")
    if isinstance(color_palette, dict):
        if group is None:
            raise ValueError("'color_palette' cannot be a named vector when 'group' is NULL.")
        missing_grps = [g for g in group_levels if g not in color_palette]
        if missing_grps:
            raise ValueError("'color_palette' is a named vector but has no color for group(s): "
                             + ", ".join(missing_grps))
        color_palette = [color_palette[g] for g in group_levels]
    elif len(cp) > 1:
        color_palette = _r.rep_len(cp, len(group_levels)) if group is not None else list(cp)
    else:
        color_palette = cp[0]
    # Only ship the columns the chart needs
    plot_data = df.loc[:, _r.unique([y] + ([] if group is None else [group]))]
    return Widget(
        data=plot_data,
        scripts=ddplot_script("violinplot.js"),
        width=width,
        height=height,
        name="violin_plot",
        options={
            "y": y,
            "group": group,
            "groupLevels": group_levels,
            "bandwidth": bandwidth,
            "span": span,
            "scale": scale,
            "box": box,
            "meanline": mean_line,
            "points": points,
            "jitter": jitter,
            "pointRadius": point_radius,
            "pointOpacity": point_opacity,
            "sort": sort,
            "colorPalette": color_palette,
            "fillOpacity": fill_opacity,
            "lineWidth": line_width,
            "violinWidth": violin_width,
            "hover": hover,
            "animate": animate,
            "ytitle": y_title,
            "ytitleFontSize": y_title_font_size,
            "xtitle": x_title,
            "xtitleFontSize": x_title_font_size,
            "title": title,
            "titleFontSize": title_font_size,
            "xFontSize": x_font_size,
            "yFontSize": y_font_size,
            "font": font,
            "bgcol": bg_col,
            "axisCol": axis_col,
            "gridCol": grid_col,
        },
    )
