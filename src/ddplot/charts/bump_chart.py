from __future__ import annotations

import pandas as pd

from .. import _r
from .._utils import ddplot_script
from .._widget import Widget


def bump_chart(
    data,
    x,
    y,
    group,
    ranked=False,
    rank_order="desc",
    colors=None,
    highlight=None,
    grey_col="#d3d3d3",
    line_width=3,
    circle_radius=11,
    show_rank=True,
    title=None,
    title_font_size=16,
    x_font_size=11,
    label_font_size=11,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    axis_col="black",
    width=None,
    height=None,
) -> Widget:
    """Create a bump chart.

    A bump chart shows how the *rank* of several entities changes across
    successive time periods. Each entity is drawn as a smooth line that moves
    up or down as it overtakes, or is overtaken by, the others, with a circle
    at every period showing its rank. Popularised by the Financial Times, The
    Economist and FiveThirtyEight (league tables, election polls, country
    rankings), it is the clearest way to tell a "who is ahead?" story when the
    order matters more than the exact values.

    The data must be in long format: one row per entity and period. By default
    the ranks are computed per period from the numeric ``y`` column (rank 1 =
    highest value). Set ``ranked = True`` if ``y`` already contains the ranks.

    Parameters
    ----------
    data
        The data frame containing the variables to consider, in long format
        (one row per group and period).
    x
        The name of the column holding the time period. Numeric and date
        columns are ordered chronologically, categorical columns follow the
        order of their categories and character columns follow their order of
        appearance.
    y
        The name of the numeric column holding the value to rank (or the rank
        itself when ``ranked = True``).
    group
        The name of the column identifying each entity (one line per entity).
        Each group can appear at most once per period.
    ranked
        Whether ``y`` already contains ranks. Defaults to ``False``, in which
        case ranks are computed per period from ``y``.
    rank_order
        How ranks are computed when ``ranked = False``. One of ``"desc"``
        (default, the highest value gets rank 1) or ``"asc"`` (the lowest value
        gets rank 1). Ties are broken by order of appearance in the data.
    colors
        Optional. A list of colors, recycled across the groups in order of
        appearance, or a dict mapping group names to colors. Colors must be
        valid CSS colors (e.g. ``"steelblue"`` or ``"#1f77b4"``). Defaults to
        the D3 Tableau 10 palette.
    highlight
        Optional. A list of group names to highlight. All other groups are
        drawn in ``grey_col``.
    grey_col
        Color used for groups that are not highlighted. Defaults to
        ``"#d3d3d3"``.
    line_width
        Width of the lines in pixels. Defaults to ``3``.
    circle_radius
        Maximum radius of the circles in pixels. It is reduced automatically
        when there are many groups or periods. Defaults to ``11``.
    show_rank
        Whether to print the rank number inside each circle. Defaults to
        ``True``.
    title
        Optional. Title of the chart.
    title_font_size
        Font size of the chart title. Defaults to ``16``.
    x_font_size
        Font size of the period labels on the x-axis. Defaults to ``11``.
    label_font_size
        Font size of the group labels drawn at both ends of each line. Defaults
        to ``11``.
    font
        The font family used for all text. Defaults to ``"Verdana, Geneva,
        Tahoma, sans-serif"``.
    bg_col
        Background color of the SVG. Defaults to ``"white"``.
    axis_col
        Color of the period labels, grid lines and title. Defaults to
        ``"black"``.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        An SVG bump chart.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    data = _r.as_df(data)
    if data is None:
        raise ValueError("'data' must be a data frame.")
    for c in (x, y, group):
        if not _r.has_col(data, c):
            raise ValueError("Column '" + str(c) + "' not found in data.")
    if not _r.is_numeric(_r.col(data, y)):
        raise ValueError("Column '" + y + "' must be numeric.")
    if not _r.is_bool(ranked):
        raise ValueError("'ranked' must be TRUE or FALSE.")
    if rank_order not in ("desc", "asc"):
        raise ValueError("'rank_order' must be one of 'desc' or 'asc'.")
    if not _r.is_number(line_width) or line_width <= 0:
        raise ValueError("'line_width' must be a positive number.")
    if not _r.is_number(circle_radius) or circle_radius <= 0:
        raise ValueError("'circle_radius' must be a positive number.")
    if colors is not None and not _r.is_character_vec(colors):
        raise ValueError("'colors' must be a character vector of colors.")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    # Period order: chronological for numeric/Date, level order for factors,
    # order of appearance otherwise
    xv = _r.col(data, x)
    xs = _r.as_character(xv)
    if _r.is_factor(xv):
        periods = _r.factor_levels(xv)
    elif _r.is_numeric(xv) or _r.is_date(xv) or _r.is_datetime(xv):
        key = _r.as_numeric(xv) if _r.is_numeric(xv) else _r.time_ms(xv)
        seen = {}
        for k, s in zip(key, xs):
            if s is not None and k == k and k not in seen:
                seen[k] = s
        periods = [seen[k] for k in sorted(seen)]
    else:
        periods = _r.unique(xs)
    periods = [p for p in periods if p is not None]
    yv = _r.col(data, y).reset_index(drop=True)
    gs = _r.as_character(_r.col(data, group))
    df = pd.DataFrame({"x": xs, "y": yv, "group": gs})
    keep = [a is not None and b is not None and not _r.is_na(v) for a, v, b in zip(xs, yv.tolist(), gs)]
    df = df[keep].reset_index(drop=True)
    if df.duplicated(["x", "group"]).any():
        raise ValueError("Each value of '" + group + "' must appear at most once per value of '"
                         + x + "'. Aggregate your data first.")
    if highlight is not None:
        highlight = [_r.r_str(h) for h in _r.as_vec(highlight)]
        present = set(df["group"])
        missing_hl = [h for h in _r.unique(highlight) if h not in present]
        if missing_hl:
            raise ValueError("'highlight' contains values not found in column '" + group + "': "
                             + ", ".join(missing_hl))
    # A named colors vector becomes a group -> color map in JS
    if colors is not None and not isinstance(colors, dict):
        colors = _r.as_vec(colors)
    return Widget(
        data=df,
        scripts=ddplot_script("bumpchart.js"),
        width=width,
        height=height,
        name="bump_chart",
        options={
            "periods": periods,
            "ranked": ranked,
            "rankOrder": rank_order,
            "colors": [] if colors is None else colors,
            "highlight": [] if highlight is None else highlight,
            "greyCol": grey_col,
            "lineWidth": line_width,
            "circleRadius": circle_radius,
            "showRank": show_rank,
            "title": title,
            "titleFontSize": title_font_size,
            "xFontSize": x_font_size,
            "labelFontSize": label_font_size,
            "font": font,
            "bgcol": bg_col,
            "axisCol": axis_col,
        },
    )
