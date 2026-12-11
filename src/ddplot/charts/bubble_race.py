from __future__ import annotations

import warnings

import numpy as np

from .. import _r
from .._utils import ddplot_script, match_arg, race_colors, race_player_options, race_prepare
from .._widget import Widget
from ._race import chr_vec, is_chr_or_factor, paste_key, single_unnamed


def bubble_race(
    data,
    x,
    y,
    id,
    time,
    size=None,
    group=None,
    x_scale=("linear", "log"),
    y_scale=("linear", "log"),
    size_range=(3, 40),
    fill=None,
    color_category=None,
    opacity=0.85,
    highlight=None,
    trails=False,
    labels=5,
    legend=None,
    size_legend=True,
    buttons=True,
    x_title=None,
    y_title=None,
    size_title=None,
    agg=("mean", "sum", "max", "min", "last"),
    fill_gaps=True,
    frame_dur=1000,
    ease="Linear",
    autoplay=True,
    loop=False,
    controls=True,
    start_frame="first",
    time_format=None,
    title=None,
    title_font_size=20,
    subtitle=None,
    subtitle_font_size=13,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    axis_col="#333333",
    grid_col="#ebebeb",
    value_format=None,
    value_prefix="",
    value_suffix="",
    tooltip=True,
    width=None,
    height=None,
) -> Widget:
    """Create an animated bubble chart race (Gapminder style).

    Draws one bubble per item (``id``) at its ``x`` and ``y`` values, sized by
    ``size`` and coloured by ``group``, and animates the bubbles smoothly from
    one period (``time``) to the next, in the style of the famous Gapminder
    chart by Hans Rosling. The axes are fixed over the whole race so that every
    move means something, the current period is drawn as a large faded
    watermark behind the bubbles, and items that appear or disappear fade in
    and out. Periods can be numbers (years), dates or strings / categorical
    columns.

    Parameters
    ----------
    data
        The data frame containing the variables to consider, in long format
        (one row per item and period).
    x
        The name of the numeric column drawn on the horizontal axis.
    y
        The name of the numeric column drawn on the vertical axis.
    id
        The name of the column identifying the items (one bubble per value).
    time
        The name of the column giving the period: numeric (e.g. years), dates,
        date-times, categorical or string (sorted, or in order of the
        categories).
    size
        Optional. The name of a numeric, non-negative column giving the size of
        the bubbles (their area is proportional to it). Without it, every
        bubble has the same radius (7 pixels, or ``size_range[1]`` if larger).
    group
        Optional. The name of a column grouping the items (e.g. a continent).
        It sets the colours and adds a clickable legend.
    x_scale
        The scales of the axes: ``"linear"`` (default) or ``"log"``. On a log
        scale, values that are not positive are dropped (with a warning). Both
        can be switched from the chart.
    y_scale
        The scales of the axes: ``"linear"`` (default) or ``"log"``. On a log
        scale, values that are not positive are dropped (with a warning). Both
        can be switched from the chart.
    size_range
        A list of 2 numbers: the smallest and the largest bubble radius in
        pixels (the largest is reduced on small charts). Defaults to ``[3,
        40]``.
    fill
        Optional. The colours of the bubbles. With ``group``, one colour per
        group (a dict maps colours to groups). Without ``group``, a single
        colour for every bubble, or one colour per item (recycled; a dict maps
        colours to items). Defaults to a built-in palette.
    color_category
        Optional. The name of a D3 categorical colour scheme used instead of
        the built-in palette, e.g. ``"Tableau10"``, ``"Set2"`` or ``"Dark2"``.
        Ignored when ``fill`` is given.
    opacity
        The opacity of the bubbles, from 0 to 1. Defaults to 0.85.
    highlight
        Optional. A list of items to follow from the start (their trails and
        labels are drawn, the others are dimmed).
    trails
        Boolean. Draw the trail of every bubble (best with a few items). It can
        be switched from the chart. Defaults to ``False``.
    labels
        The number of bubbles labelled with their name: the largest ones (by
        ``size``, or by ``y`` without ``size``). Use ``0`` or ``False`` for
        none and ``True`` for all (labels that would overlap are skipped).
        Followed bubbles are always labelled; while some bubbles are followed,
        only they are labelled. Defaults to 5.
    legend
        Boolean. Show the group legend. When ``None`` (default), it is shown
        when ``group`` is used.
    size_legend
        Boolean. Show a legend of reference circles for ``size``, drawn in the
        emptiest corner of the plot. Defaults to ``True``.
    buttons
        Boolean. Show the buttons at the top right (log scales, trails, clear).
        Defaults to ``True``.
    x_title
        Optional. The titles of the axes. They default to the names of ``x``
        and ``y``; use ``""`` to hide them.
    y_title
        Optional. The titles of the axes. They default to the names of ``x``
        and ``y``; use ``""`` to hide them.
    size_title
        Optional. The title of the size legend and the name of the size in the
        tooltip. Defaults to the name of ``size``.
    agg
        How rows with the same item and period are combined: ``"mean"``
        (default), ``"sum"``, ``"max"``, ``"min"`` or ``"last"``.
    fill_gaps
        Boolean. Interpolate the values of an item between the periods where it
        is known, so that it does not blink out in a gap. Defaults to ``True``.
    frame_dur
        The duration of one period, in milliseconds. Defaults to 1000.
    ease
        The easing used between two periods, the name of a D3 easing function
        without the "ease" prefix: ``"Linear"`` (default, a smooth continuous
        motion), ``"CubicInOut"`` (a short pause at each period),
        ``"QuadInOut"``, ...
    autoplay
        Boolean. Start playing when the chart scrolls into view. Defaults to
        ``True``.
    loop
        Boolean. Start again at the end. It can be switched from the player.
        Defaults to ``False``.
    controls
        Boolean. Show the player (play / pause, timeline, speed, loop) at the
        bottom. Defaults to ``True``.
    start_frame
        The first period shown: ``"first"`` (default), ``"last"`` or a period
        number (1 for the first one).
    time_format
        Optional. A d3-time-format string used for date and date-time periods,
        e.g. ``"%b %Y"``. Chosen from the spacing of the periods by default.
    title
        Optional. The title of the plot.
    title_font_size
        The font size of the plot title. Defaults to 20.
    subtitle
        Optional. A subtitle drawn under the title.
    subtitle_font_size
        The font size of the subtitle. Defaults to 13.
    font
        The font family of the texts. Defaults to "Verdana, Geneva, Tahoma,
        sans-serif".
    bg_col
        The background colour of the SVG. Defaults to "white".
    axis_col
        The colour of the axes, labels and titles. Defaults to "#333333".
    grid_col
        The colour of the grid lines. Defaults to "#ebebeb"; use ``None`` to
        hide them.
    value_format
        Optional. A d3-format string for the values, e.g. ``",.0f"`` or
        ``".3s"``. A single string applies to ``x``, ``y`` and ``size``; a dict
        sets them one by one, e.g. ``{"x": "$,.0f", "y": ".1f"}``.
    value_prefix
        Optional. Text added before or after the values, e.g. ``"$"`` or ``"
        years"``. As for ``value_format``, a single string applies to every
        value and a dict sets them one by one, e.g. ``value_prefix = {"x":
        "$"}``.
    value_suffix
        Optional. Text added before or after the values, e.g. ``"$"`` or ``"
        years"``. As for ``value_format``, a single string applies to every
        value and a dict sets them one by one, e.g. ``value_prefix = {"x":
        "$"}``.
    tooltip
        Boolean. Show a tooltip on hover. Defaults to ``True``.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        An animated, interactive SVG bubble chart (an r2d3 htmlwidget).
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.

    Notes
    -----
    **Interactions.** - The player at the bottom plays and pauses the race
    (also with the space bar), the timeline can be dragged or clicked, the
    arrow keys step one period, Home and End jump to the first and last period;
    speed and loop buttons sit on the right.

    - Hover a bubble to highlight it: guides are drawn to both axes with the
      values on the axes, and a tooltip lists its group, its values and their
      change over the last period. The tooltip stays on the bubble and keeps
      updating while the race plays.
    - Click a bubble to follow it: its trail (its path through every period so
      far, with a dot per period) is drawn, its label stays on, and the other
      bubbles are dimmed. Click it again to stop following it. Several bubbles
      can be followed. Hover a trail dot to see the values of that period,
      click it to jump to that period. Escape stops following every bubble.
    - The buttons at the top right switch the x and y axes between linear and
      log scales (when the values are all positive), show the trails of every
      bubble, and clear the followed bubbles.
    - Click a legend entry to hide or show a group, double-click it to isolate
      it. Hovering a legend entry highlights the group.
    """
    x_scale = match_arg(x_scale, ["linear", "log"], "x_scale")
    y_scale = match_arg(y_scale, ["linear", "log"], "y_scale")
    agg = match_arg(agg, ["mean", "sum", "max", "min", "last"], "agg")
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame")

    def is_col(v):
        return isinstance(v, str) and _r.has_col(df, v)

    for k, v in (("x", x), ("y", y), ("id", id), ("time", time)):
        if not is_col(v):
            raise ValueError("'" + k + "' must be the name of a column of 'data'")
    if not _r.is_numeric(_r.col(df, x)):
        raise ValueError("'x' must be a numeric column")
    if not _r.is_numeric(_r.col(df, y)):
        raise ValueError("'y' must be a numeric column")
    if size is not None:
        if not is_col(size):
            raise ValueError("'size' must be the name of a column of 'data'")
        if not _r.is_numeric(_r.col(df, size)):
            raise ValueError("'size' must be a numeric column")
    if group is not None and not is_col(group):
        raise ValueError("'group' must be the name of a column of 'data'")
    sr = _r.as_vec(size_range)
    if len(sr) != 2 or not all(_r.is_number(v) and not _r.is_na(v) for v in sr) or sr[0] < 0 or sr[1] < sr[0]:
        raise ValueError("'size_range' must be two numbers, the smallest and the largest radius (0 <= min <= max)")
    if not _r.is_number(opacity) or _r.is_na(opacity) or opacity < 0 or opacity > 1:
        raise ValueError("'opacity' must be a number between 0 and 1")
    if not isinstance(font, str) or ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    if color_category is not None and not isinstance(color_category, str):
        raise ValueError("'color_category' must be the name of a D3 colour scheme, e.g. \"Tableau10\"")
    if _r.is_true(labels):
        labels = -1
    elif _r.is_false(labels) or labels is None:
        labels = 0
    elif not _r.is_number(labels) or _r.is_na(labels) or labels < 0:
        raise ValueError("'labels' must be a number of bubbles to label, TRUE (all) or FALSE (none)")
    if highlight is not None and not is_chr_or_factor(highlight):
        raise ValueError("'highlight' must be a character vector of items")

    df = df.copy()

    def drop_bad(c, bad, what):
        if bad.any():
            warnings.warn("%d %s of '%s' dropped" % (bad.sum(), what, c))
            vals = _r.as_numeric(_r.col(df, c))
            df[c] = np.where(bad, np.nan, vals)

    with np.errstate(invalid="ignore"):
        if x_scale == "log":
            drop_bad(x, _r.as_numeric(_r.col(df, x)) <= 0, "non-positive values (log scale)")
        if y_scale == "log":
            drop_bad(y, _r.as_numeric(_r.col(df, y)) <= 0, "non-positive values (log scale)")
        if size is not None:
            drop_bad(size, _r.as_numeric(_r.col(df, size)) < 0, "negative values")

    def per_value(v, arg, default):
        out = {"x": default, "y": default, "size": default}
        if v is None:
            return out
        if isinstance(v, dict):
            if not all(isinstance(e, str) for e in v.values()):
                raise ValueError("'" + arg + "' must be a character string or a named character vector")
            if any(k not in ("x", "y", "size") for k in v):
                raise ValueError("the names of '" + arg + "' must be among x, y and size")
            out.update(v)
            return out
        vals = _r.as_vec(v)
        if not all(isinstance(e, str) for e in vals):
            raise ValueError("'" + arg + "' must be a character string or a named character vector")
        if len(vals) != 1:
            raise ValueError("'" + arg + "' must be a single string or a named vector (names x, y, size)")
        return {"x": vals[0], "y": vals[0], "size": vals[0]}

    fmts = per_value(value_format, "value_format", None)
    pres = per_value(value_prefix, "value_prefix", "")
    sufs = per_value(value_suffix, "value_suffix", "")
    values = _r.unique([v for v in (x, y, size) if v is not None])
    r = race_prepare(df, id=id, time=time, values=values, group=group, agg=agg,
                     fill_gaps=_r.is_true(fill_gaps))
    group_levels = None
    if group is not None:
        gv = _r.col(df, group)
        gvals = _r.as_character(gv)
        group_levels = _r.factor_levels(gv) if _r.is_factor(gv) else \
            _r.sort_str(_r.unique(g for g in gvals if g is not None))
        if any(g is None for g in gvals):
            group_levels = group_levels + ["(missing)"]
        present = set(r["groups"])
        group_levels = [g for g in group_levels if g in present]
    keys = r["items"] if group is None else group_levels
    colors = None
    if fill is not None:
        if group is not None and single_unnamed(fill):
            colors = race_colors(keys)  # a single colour cannot tell groups apart
        else:
            colors = race_colors(keys, fill)
    elif color_category is None:
        colors = race_colors(keys)
    if highlight is not None:
        highlight = _r.unique(chr_vec(highlight))
        miss = [h for h in highlight if h not in r["items"]]
        if miss:
            warnings.warn("'highlight' items not found in '" + id + "': " + ", ".join(miss))
        highlight = [h for h in highlight if h in r["items"]]
    player = race_player_options(frame_dur, ease, autoplay, loop, controls, start_frame, time_format)
    player["stateKey"] = paste_key("bubble", id, time, x, y, size, group)

    return Widget(
        data=None,
        scripts=ddplot_script(["racekit.js", "bubblerace.js"]),
        width=width,
        height=height,
        name="bubble_race",
        options={
            "race": r,
            "player": player,
            "stateKey": player["stateKey"],
            "xName": x,
            "yName": y,
            "sizeName": size,
            "groupName": group,
            "timeName": time,
            "groupLevels": group_levels,
            "colors": colors,
            "colorCategory": color_category,
            "xScale": x_scale,
            "yScale": y_scale,
            "sizeRange": [float(v) for v in sr],
            "opacity": opacity,
            "highlight": highlight,
            "trails": _r.is_true(trails),
            "labels": float(labels),
            "legend": (group is not None) if legend is None else _r.is_true(legend),
            "sizeLegend": _r.is_true(size_legend) and size is not None,
            "buttons": _r.is_true(buttons),
            "xtitle": x if x_title is None else x_title,
            "ytitle": y if y_title is None else y_title,
            "sizeTitle": size if size_title is None else size_title,
            "formats": fmts,
            "prefixes": pres,
            "suffixes": sufs,
            "tooltip": _r.is_true(tooltip),
            "title": title,
            "titleFontSize": title_font_size,
            "subtitle": subtitle,
            "subtitleFontSize": subtitle_font_size,
            "font": font,
            "bgcol": bg_col,
            "axisCol": axis_col,
            "gridCol": None if grid_col is None or _r.is_na(grid_col) else grid_col,
        },
    )
